# Local Vietnamese TTS with ViZipVoice

This feature adds spoken Vietnamese text-to-speech to Phòng Thu. It is separate
from the DiffSinger singing API. It must never be presented as singing.

## Known-good local runtime

The currently verified Windows 11 / Python 3.12 CPU environment is:

- Python: D:\DiffSinger-CPU\tts\ViZipvoice\.venv\Scripts\python.exe
- PyTorch: 2.16.0+cpu
- TorchAudio: 2.11.0+cpu
- TorchCodec: 0.17.0
- NumPy: 1.26.4
- Lhotse: 1.32.0 (Windows os.uname compatibility shim required)
- TensorBoard: 2.22.0
- Checkpoint: D:\DiffSinger-CPU\models\ViZipvoice\checkpoint-1860000.pt
- Model output: mono WAV at 24 kHz
- Local CPU benchmark: 50.97 seconds of speech in 224.9 seconds (RTF 4.397).

The existing model environment is intentionally separate from the DiffSinger environment.

## Start

Run start_phongthu.ps1 from Windows PowerShell 5.1. The launcher sets all TTS
paths and cache variables for that server process and starts the loopback-only
server. Open:

- Composer / SVS integration: http://127.0.0.1:8765/
- Vietnamese spoken TTS: http://127.0.0.1:8765/tts.html

The launcher expects the project to be checked out at D:\DiffSinger-CPU\source.
Edit its paths if your checkout is elsewhere.

## TTS HTTP API

GET /api/tts/status reports whether the configured Python, source, model config,
checkpoint, tokens and runner files exist. It does not claim the neural model
is already resident in memory.

POST /api/tts accepts multipart/form-data:

- reference_audio: WAV/MP3/M4A/FLAC/OGG/AAC/WMA, maximum 24 MiB
- prompt_text: exact transcript matching the selected reference segment
- start_seconds: offset of the reference clip
- text: Vietnamese text to speak, maximum 5,000 characters
- num_step: 8-24 (default 16)
- speed: 0.6-1.4 (default 1.0)

The worker decodes/resamples to mono 24 kHz and crops a maximum 3-second reference
segment to prevent the unbounded attention allocation observed with a 176-second
song file. The transcript must match the chosen 3-second segment. Use a clear
spoken sample, ideally a single speaker without music. A song recording is a poor
voice-cloning prompt and does not make this a singing model.

Only one TTS job runs at a time. Uploads are limited, requests are same-origin,
and the default local server binds to 127.0.0.1. The worker is run with the
dedicated ViZipVoice Python environment. Outputs are temporary HTTP responses;
the browser can download the WAV.

## CPU performance

The first known-good test produced 50.97 seconds of speech in 224.9 seconds,
with RTF 4.397. This establishes correctness, not interactive speed. Shorter
paragraphs are faster; reduce num_step to 8 or 12 for a speed/quality trade-off.
Vocoder time was under one second, so the ZipVoice acoustic model dominates
inference time. No claim is made that the k2 optimization is installed.

## Security and consent

Use only your own reference voice or a voice whose speaker has explicitly
authorized cloning. Keep the server bound to loopback. Do not expose this simple
development server to a LAN, public network, reverse proxy, or production host.
Audio and text are submitted only to this local service by the UI.

## Difference between TTS and singing

ViZipVoice speaks text. The existing /api/sing endpoint remains separate and
continues to require a licensed, Vietnamese-trained SVS checkpoint, compatible
phoneme dictionary, acoustic model, vocoder and actual singing smoke test.
No speech output, browser oscillator or TTS WAV may be labeled as AI singing.
