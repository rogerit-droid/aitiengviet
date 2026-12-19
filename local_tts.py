"""Bounded, loopback-only HTTP adapter for the separate ViZipVoice CPU runtime.

The singing endpoint is deliberately untouched. TTS is a different task and always
returns speech WAV; it must never be reported as DiffSinger singing.
"""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
import threading
import time
from email import policy
from email.parser import BytesParser
from pathlib import Path
from urllib.parse import urlsplit

MAX_REQUEST_BYTES = 26 * 1024 * 1024
MAX_REFERENCE_BYTES = 24 * 1024 * 1024
MAX_TEXT_CHARS = 5000
MAX_PROMPT_CHARS = 500
ALLOWED_AUDIO_EXTENSIONS = {".wav", ".mp3", ".m4a", ".flac", ".ogg", ".aac", ".wma"}
_TTS_LOCK = threading.BoundedSemaphore(value=1)


def _json(handler, status: int, payload: dict) -> None:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(body)


def _config() -> dict:
    python = Path(os.environ.get("PHONGTHU_TTS_PYTHON", "")).expanduser()
    source = Path(os.environ.get("PHONGTHU_TTS_SOURCE", "")).expanduser()
    model = Path(os.environ.get("PHONGTHU_TTS_MODEL_DIR", "")).expanduser()
    runner = Path(os.environ.get("PHONGTHU_TTS_RUNNER", Path(__file__).with_name("vizipvoice_runner.py"))).expanduser()
    checkpoint = model / os.environ.get("PHONGTHU_TTS_CHECKPOINT", "checkpoint-1860000.pt")
    required = {
        "python": python,
        "source": source / "zipvoice" / "vizipvoice.py",
        "model": model / "config.json",
        "checkpoint": checkpoint,
        "tokens": model / "tokens.txt",
        "runner": runner,
    }
    missing = [f"{name}: {path}" for name, path in required.items() if not path.is_file()]
    return {
        "python": python,
        "source": source,
        "model": model,
        "runner": runner,
        "checkpoint": checkpoint,
        "missing": missing,
        "threads": max(1, min(int(os.environ.get("PHONGTHU_TTS_THREADS", "12")), 20)),
        "timeout": max(60, min(int(os.environ.get("PHONGTHU_TTS_TIMEOUT_SECONDS", "1800")), 3600)),
        "log_dir": Path(os.environ.get("PHONGTHU_TTS_LOG_DIR", Path(__file__).resolve().parent / "logs")),
    }


def tts_status() -> dict:
    cfg = _config()
    return {
        "configured": not cfg["missing"],
        "model_files_present": not cfg["missing"],
        "execution_device": "CPU",
        "sample_rate": 24000,
        "max_reference_seconds": 3,
        "max_text_characters": MAX_TEXT_CHARS,
        "single_job_limit": True,
        "missing": cfg["missing"],
        "message": (
            "ViZipVoice da duoc cau hinh. Model se duoc nap khi tao tung job."
            if not cfg["missing"]
            else "Chua cau hinh du duong dan ViZipVoice. Kiem tra start_phongthu.ps1."
        ),
    }


def _same_origin(handler) -> bool:
    # The service is intentionally loopback-only on port 8765. Reject arbitrary
    # Host headers as a defense against DNS-rebinding access from web pages.
    host = handler.headers.get("Host", "").lower()
    if host not in {"127.0.0.1:8765", "localhost:8765"}:
        return False
    origin = handler.headers.get("Origin")
    if not origin:
        return True
    try:
        return urlsplit(origin).netloc.lower() == host
    except Exception:
        return False


def _parse_multipart(content_type: str, body: bytes) -> tuple[dict[str, str], tuple[str, bytes]]:
    header = (
        f"MIME-Version: 1.0\r\nContent-Type: {content_type}\r\n\r\n".encode("ascii")
        + body
    )
    message = BytesParser(policy=policy.default).parsebytes(header)
    if not message.is_multipart():
        raise ValueError("Yeu cau phai la multipart/form-data.")
    fields: dict[str, str] = {}
    reference: tuple[str, bytes] | None = None
    for part in message.iter_parts():
        name = part.get_param("name", header="content-disposition")
        if not name:
            continue
        payload = part.get_payload(decode=True) or b""
        filename = part.get_filename()
        if filename:
            if name != "reference_audio":
                continue
            extension = Path(filename).suffix.lower()
            if extension not in ALLOWED_AUDIO_EXTENSIONS:
                raise ValueError("Dinh dang am thanh khong duoc ho tro.")
            if len(payload) > MAX_REFERENCE_BYTES:
                raise ValueError("File tham chieu vuot qua 24 MB.")
            reference = (f"reference{extension}", payload)
        else:
            charset = part.get_content_charset() or "utf-8"
            fields[name] = payload.decode(charset, errors="strict")
    if reference is None or not reference[1]:
        raise ValueError("Ban chua chon file giong tham chieu.")
    return fields, reference


def handle_tts(handler) -> None:
    """Handle POST /api/tts and return WAV bytes or a JSON error."""
    if not _same_origin(handler):
        return _json(handler, 403, {"error": "Tu choi yeu cau khac nguon."})

    try:
        length = int(handler.headers.get("Content-Length", "0"))
    except ValueError:
        return _json(handler, 400, {"error": "Content-Length khong hop le."})
    if length < 1 or length > MAX_REQUEST_BYTES:
        return _json(handler, 413, {"error": "Yeu cau vuot gioi han 26 MB."})

    content_type = handler.headers.get("Content-Type", "")
    if not content_type.lower().startswith("multipart/form-data;"):
        return _json(handler, 415, {"error": "Hay gui multipart/form-data."})

    if not _TTS_LOCK.acquire(blocking=False):
        return _json(handler, 429, {"error": "TTS dang xu ly mot job khac. Vui long thu lai sau."})

    started = time.perf_counter()
    try:
        raw = handler.rfile.read(length)
        if len(raw) != length:
            return _json(handler, 400, {"error": "Body upload khong day du."})
        fields, reference = _parse_multipart(content_type, raw)

        text = fields.get("text", "").strip()
        prompt_text = fields.get("prompt_text", "").strip()
        if not text:
            return _json(handler, 400, {"error": "Ban chua nhap noi dung can doc."})
        if len(text) > MAX_TEXT_CHARS:
            return _json(handler, 413, {"error": f"Noi dung vuot {MAX_TEXT_CHARS} ky tu."})
        if not prompt_text:
            return _json(handler, 400, {"error": "Transcript giong tham chieu khong duoc de trong."})
        if len(prompt_text) > MAX_PROMPT_CHARS:
            return _json(handler, 400, {"error": f"Transcript tham chieu toi da {MAX_PROMPT_CHARS} ky tu."})

        try:
            offset = float(fields.get("start_seconds", "0"))
            speed = float(fields.get("speed", "1.0"))
            steps = int(fields.get("num_step", "16"))
        except (TypeError, ValueError):
            return _json(handler, 400, {"error": "Thoi diem, toc do hoac so buoc khong hop le."})
        if not (0 <= offset <= 3600):
            return _json(handler, 400, {"error": "Thoi diem bat dau phai tu 0 den 3600 giay."})
        if not (0.6 <= speed <= 1.4):
            return _json(handler, 400, {"error": "Toc do chi duoc tu 0,6 den 1,4."})
        if not (8 <= steps <= 24):
            return _json(handler, 400, {"error": "So buoc chi duoc tu 8 den 24."})

        cfg = _config()
        if cfg["missing"]:
            return _json(handler, 503, {
                "error": "ViZipVoice chua duoc cau hinh.",
                "missing": cfg["missing"],
            })

        cfg["log_dir"].mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="phongthu-tts-") as temp_name:
            temp = Path(temp_name)
            ref_path = temp / reference[0]
            ref_path.write_bytes(reference[1])
            out_path = temp / "speech.wav"
            job = {
                "source": str(cfg["source"]),
                "model_dir": str(cfg["model"]),
                "checkpoint_name": cfg["checkpoint"].name,
                "reference_audio": str(ref_path),
                "reference_start_seconds": offset,
                "prompt_text": prompt_text,
                "text": text,
                "output_path": str(out_path),
                "num_step": steps,
                "speed": speed,
                "threads": cfg["threads"],
            }
            config_path = temp / "job.json"
            config_path.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
            command = [str(cfg["python"]), str(cfg["runner"]), str(config_path)]
            try:
                proc = subprocess.run(
                    command,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=cfg["timeout"],
                    cwd=str(cfg["runner"].parent),
                    env=os.environ.copy(),
                    check=False,
                )
            except subprocess.TimeoutExpired:
                return _json(handler, 504, {"error": "TTS vuot thoi gian cho. Hay giam do dai van ban."})

            log_name = f"tts-{time.strftime('%Y%m%d-%H%M%S')}-{time.time_ns()}.log"
            log_path = cfg["log_dir"] / log_name
            log_path.write_text(
                "===== JOB =====\n"
                + json.dumps({k: v for k, v in job.items() if k not in {"text", "prompt_text"}}, ensure_ascii=False)
                + "\n===== STDOUT =====\n" + proc.stdout
                + "\n===== STDERR =====\n" + proc.stderr,
                encoding="utf-8",
            )
            if proc.returncode != 0 or not out_path.is_file():
                detail = (proc.stderr or proc.stdout)[-1800:]
                return _json(handler, 502, {
                    "error": "ViZipVoice khong tao duoc WAV.",
                    "detail": detail,
                    "log": str(log_path),
                })
            wav = out_path.read_bytes()
            if len(wav) < 44 or wav[:4] != b"RIFF" or wav[8:12] != b"WAVE":
                return _json(handler, 502, {"error": "Model tra ve file WAV khong hop le.", "log": str(log_path)})

        handler.send_response(200)
        handler.send_header("Content-Type", "audio/wav")
        handler.send_header("Content-Length", str(len(wav)))
        handler.send_header("Cache-Control", "no-store")
        handler.send_header("X-PhOng-Thu-Elapsed-Seconds", f"{time.perf_counter() - started:.2f}")
        handler.end_headers()
        handler.wfile.write(wav)
    except (ValueError, UnicodeDecodeError) as exc:
        _json(handler, 400, {"error": str(exc)})
    except Exception:
        _json(handler, 500, {"error": "Loi dich vu TTS cuc bo. Kiem tra log server."})
    finally:
        _TTS_LOCK.release()
