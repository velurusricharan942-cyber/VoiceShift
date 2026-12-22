#!/bin/bash
set -e

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if ! command -v brew >/dev/null 2>&1; then
    echo "Install Homebrew first: https://brew.sh"
    exit 1
fi

echo "Installing system dependencies..."

brew install python@3.12 ffmpeg whisper.cpp

echo "Creating Python environment..."

python3.12 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
python -m pip check

echo "Installing frontend dependencies..."

cd frontend
npm ci
npm run build
cd "$ROOT"

mkdir -p models outputs uploads

if [ ! -f models/ggml-base.en.bin ]; then
    echo "Downloading Whisper model..."

    curl -fL \
      https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.en.bin \
      -o models/ggml-base.en.bin.tmp

    mv models/ggml-base.en.bin.tmp models/ggml-base.en.bin
fi

echo "VoiceShift installation complete."
echo "Run: ./scripts/run.sh"
