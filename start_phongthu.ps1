$ErrorActionPreference = "Stop"

$ROOT = "D:\DiffSinger-CPU"
$PROJECT = Join-Path $ROOT "source"
$BASEPY = Join-Path $ROOT ".venv\Scripts\python.exe"
$TTS_SOURCE = Join-Path $ROOT "tts\ViZipvoice"
$TTS_PY = Join-Path $TTS_SOURCE ".venv\Scripts\python.exe"
$MODEL = Join-Path $ROOT "models\ViZipvoice"
$LOGDIR = Join-Path $ROOT "logs"
$CACHE = Join-Path $ROOT "cache\huggingface"

foreach ($path in @($PROJECT, $BASEPY, (Join-Path $PROJECT "server.py"), $TTS_SOURCE, $TTS_PY, $MODEL, (Join-Path $MODEL "checkpoint-1860000.pt"))) {
    if (-not (Test-Path $path)) { throw "Missing Phong Thu component: $path" }
}

New-Item -ItemType Directory -Force -Path $LOGDIR, $CACHE | Out-Null

$env:PHONGTHU_TTS_PYTHON = $TTS_PY
$env:PHONGTHU_TTS_SOURCE = $TTS_SOURCE
$env:PHONGTHU_TTS_MODEL_DIR = $MODEL
$env:PHONGTHU_TTS_RUNNER = Join-Path $PROJECT "vizipvoice_runner.py"
$env:PHONGTHU_TTS_THREADS = "12"
$env:PHONGTHU_TTS_TIMEOUT_SECONDS = "1800"
$env:PHONGTHU_TTS_LOG_DIR = Join-Path $LOGDIR "tts-jobs"
$env:HF_HOME = $CACHE
$env:HUGGINGFACE_HUB_CACHE = Join-Path $CACHE "hub"
$env:HF_HUB_DISABLE_TELEMETRY = "1"
$env:HF_HUB_DISABLE_SYMLINKS_WARNING = "1"
$env:HF_HUB_DISABLE_XET = "1"
$env:PYTHONUNBUFFERED = "1"

Write-Host "========== PHONG THU LOCAL ==========" -ForegroundColor Cyan
Write-Host "Composer: http://127.0.0.1:8765/"
Write-Host "Vietnamese TTS: http://127.0.0.1:8765/tts.html"
Write-Host "Singing model: not configured until a licensed Vietnamese SVS checkpoint passes real inference."
Write-Host "TTS Python: $TTS_PY"
Write-Host "Model: $MODEL"
Write-Host "Press Ctrl+C to stop the local server." -ForegroundColor Yellow

Set-Location $PROJECT
& $BASEPY server.py
