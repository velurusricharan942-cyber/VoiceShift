#!/bin/bash
set -e

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

source .venv/bin/activate

echo "Starting VoiceShift..."

python -m uvicorn backend.main:app \
  --host 127.0.0.1 \
  --port 8000 > voiceshift-backend.log 2>&1 &

BACKEND_PID=$!

cleanup() {
    kill "$BACKEND_PID" 2>/dev/null || true
}

trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

READY=0

for i in {1..30}; do
    if curl -fs http://127.0.0.1:8000/api/health >/dev/null; then
        READY=1
        break
    fi

    if ! kill -0 "$BACKEND_PID" 2>/dev/null; then
        cat voiceshift-backend.log
        exit 1
    fi

    sleep 1
done

if [ "$READY" != "1" ]; then
    echo "Backend failed to start."
    cat voiceshift-backend.log
    exit 1
fi

echo "Backend ready."
echo "Open http://127.0.0.1:5173"

cd frontend
npm run dev
