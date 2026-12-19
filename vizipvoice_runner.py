"""One-shot local CPU inference worker for ViZipVoice.

Input: one JSON job file. Output: a validated mono 24 kHz WAV.
This is speech synthesis (TTS), not singing synthesis (SVS).
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import traceback
from collections import namedtuple
from pathlib import Path


def _windows_runtime_bootstrap() -> None:
    if os.name == "nt" and not hasattr(os, "uname"):
        Uname = namedtuple("uname_result", "sysname nodename release version machine")
        os.uname = lambda: Uname(
            "Windows",
            os.environ.get("COMPUTERNAME", ""),
            os.environ.get("OS", "Windows_NT"),
            "",
            os.environ.get("PROCESSOR_ARCHITECTURE", "AMD64"),
        )
    # Must run before importing TorchAudio/TorchCodec. This installs the
    # bundled FFmpeg DLL search path without modifying the system PATH.
    try:
        import torchcodec_ffmpeg
        torchcodec_ffmpeg.install()
    except ImportError:
        # A system FFmpeg build may still satisfy TorchCodec.
        pass


def _prepare_text(text: str, max_sentence_chars: int = 180) -> str:
    labels = {"intro", "verse", "verse 1", "verse 2", "verse 3",
              "chorus", "bridge", "outro", "pre-chorus", "post-chorus"}
    sentences = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.lower().strip(":") in labels:
            continue
        if line.startswith("(") and line.endswith(")") and len(line) <= 80:
            continue

        # Preserve normal sentence boundaries, then hard-bound unusually long
        # unpunctuated text to limit the model's attention memory on CPU.
        parts = re.split(r"(?<=[.!?。！？])\\s+", line)
        for part in parts:
            words = part.split()
            chunk = ""
            for word in words:
                candidate = (chunk + " " + word).strip()
                if chunk and len(candidate) > max_sentence_chars:
                    sentences.append(chunk.rstrip(" ,;:") + ".")
                    chunk = word
                else:
                    chunk = candidate
            if chunk:
                if chunk[-1] not in ".!?。！？":
                    chunk += "."
                sentences.append(chunk)
    return " ".join(sentences)


def main(config_path: str) -> int:
    cfg = json.loads(Path(config_path).read_text(encoding="utf-8-sig"))
    _windows_runtime_bootstrap()

    source = Path(cfg["source"]).resolve()
    sys.path.insert(0, str(source))

    import torch
    torch.set_num_threads(max(1, min(int(cfg.get("threads", 12)), 20)))
    try:
        torch.set_num_interop_threads(2)
    except RuntimeError:
        pass
    import torchaudio
    import soundfile as sf

    reference = Path(cfg["reference_audio"])
    target_rate = 24000
    waveform, sample_rate = torchaudio.load(str(reference))
    if waveform.ndim != 2 or waveform.numel() == 0:
        raise ValueError("Reference audio is empty or invalid.")
    if waveform.shape[0] > 1:
        waveform = waveform.mean(dim=0, keepdim=True)
    if sample_rate != target_rate:
        waveform = torchaudio.functional.resample(waveform, sample_rate, target_rate)

    offset = float(cfg.get("reference_start_seconds", 0.0))
    start = int(offset * target_rate)
    if start >= waveform.shape[-1]:
        raise ValueError("Reference start time exceeds the duration of the audio.")
    waveform = waveform[:, start:start + 3 * target_rate]
    seconds = waveform.shape[-1] / target_rate
    if seconds < 0.8:
        raise ValueError("Reference segment must be at least 0.8 seconds.")
    if seconds > 3.05:
        raise ValueError("Reference segment exceeded the 3-second memory safety limit.")

    prompt_text = str(cfg["prompt_text"]).strip()
    text = _prepare_text(str(cfg["text"]))
    if not prompt_text:
        raise ValueError("Reference transcript is empty.")
    if not text:
        raise ValueError("Text to synthesize is empty.")

    work = Path(cfg["output_path"]).parent
    work.mkdir(parents=True, exist_ok=True)
    normalized_reference = work / "reference_24khz_mono.wav"
    torchaudio.save(str(normalized_reference), waveform.contiguous(), target_rate)

    from zipvoice.vizipvoice import ViZipVoiceTTS
    print(f"Reference clip: {seconds:.2f}s / 24 kHz mono", flush=True)
    print("Loading local Vietnamese checkpoint and Vocos on CPU...", flush=True)
    started = time.perf_counter()
    tts = ViZipVoiceTTS(
        model_dir=cfg["model_dir"],
        checkpoint_name=cfg.get("checkpoint_name", "checkpoint-1860000.pt"),
        device="cpu",
        use_fp16=False,
        num_threads=int(cfg.get("threads", 12)),
    )
    print(f"Model load: {time.perf_counter() - started:.2f}s", flush=True)

    infer_started = time.perf_counter()
    metrics = tts.synthesize(
        prompt_wav=str(normalized_reference),
        prompt_text=prompt_text,
        text=text,
        output_path=str(cfg["output_path"]),
        num_step=max(8, min(int(cfg.get("num_step", 16)), 24)),
        guidance_scale=1.0,
        speed=max(0.6, min(float(cfg.get("speed", 1.0)), 1.4)),
        t_shift=0.5,
        target_rms=0.1,
        feat_scale=0.1,
        max_duration=300,
        seed=666,
        normalize_vietnamese=True,
        split_sentences=True,
        crossfade_ms=80,
        silence_ms=180,
        fade_in_ms=20,
        fade_out_ms=80,
    )
    elapsed = time.perf_counter() - infer_started
    output = Path(cfg["output_path"])
    info = sf.info(str(output))
    if info.samplerate != target_rate or info.channels < 1 or info.duration <= 0:
        raise RuntimeError("Generated WAV failed validation.")
    print(json.dumps({
        "status": "ok",
        "output": str(output),
        "sample_rate": info.samplerate,
        "duration_seconds": round(float(info.duration), 3),
        "inference_seconds": round(elapsed, 3),
        "rtf": metrics.get("rtf"),
        "segments": metrics.get("segments"),
    }, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise SystemExit("Usage: vizipvoice_runner.py <job.json>")
        raise SystemExit(main(sys.argv[1]))
    except Exception:
        traceback.print_exc()
        raise SystemExit(1)
