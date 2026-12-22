# VoiceShift

**Your Voice. Reimagined.**

VoiceShift is a local AI-powered voice studio optimized for Apple
Silicon. It combines text-to-speech, custom voice cloning and
audio-to-audio voice transformation in a web-based application.

## Features

- Natural AI text-to-speech generation
- Multiple male and female voice presets
- Custom voice cloning using reference recordings
- Audio-to-audio voice transformation
- Browser microphone recording
- Adjustable speech speed for preset voices
- Audio playback and WAV export
- Local AI inference without paid cloud APIs
- Single-command application launcher

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI, Uvicorn |
| Text-to-Speech | Kokoro 82M |
| Voice Cloning | Qwen3-TTS 0.6B 4-bit |
| Speech Recognition | Whisper.cpp Base English |
| AI Acceleration | Apple MLX |
| Audio Processing | FFmpeg, NumPy, SciPy |

## System Architecture

```mermaid
flowchart TD
    A[React Frontend] --> B[FastAPI Backend]
    B --> C[Text-to-Speech]
    B --> D[Voice Cloning]
    B --> E[Voice Transformation]
    C --> F[Kokoro]
    D --> G[Qwen3-TTS]
    E --> H[Whisper Transcription]
    H --> F
    H --> G
    F --> I[Generated WAV Audio]
    G --> I
    I --> A
```

## Requirements

- Apple Silicon Mac
- macOS compatible with MLX
- Python 3.12
- Node.js 22.12 or newer
- Homebrew
- FFmpeg
- Whisper.cpp

Developed on a MacBook Air M1 with 8 GB unified memory
and a 256 GB SSD.

## Installation

Clone the repository and enter the project directory:

    git clone https://github.com/velurusricharan942-cyber/voiceshift.git
    cd voiceshift

Install the application dependencies:

    chmod +x scripts/setup.sh
    ./scripts/setup.sh

## Running VoiceShift

    chmod +x scripts/run.sh
    ./scripts/run.sh

Open the frontend:

- http://127.0.0.1:5173

Backend API documentation:

- http://127.0.0.1:8000/docs

AI model files are downloaded during setup or first use.
Inference takes place locally.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/health | Backend health check |
| GET | /api/voices | List available voices |
| POST | /api/tts | Generate speech |
| POST | /api/clone | Clone a reference voice |
| POST | /api/transform | Transform uploaded speech |

## Limitations

- Optimized for Apple Silicon.
- Generation speed depends on available memory and text length.
- Voice transformation currently uses English transcription.
- Voice transformation regenerates spoken content rather than
  preserving the original recording's exact timing and emotion.
- This is a local development application.

## Responsible Use

Only clone voices that you own or have explicit permission to use.
Do not use generated audio for impersonation, deception or fraud.

Personal voice recordings and generated audio are excluded
from this repository.

## Acknowledgments

VoiceShift is an independently implemented Apple Silicon-focused
voice studio inspired by the functionality of AudioNova.

- AudioNova:
  https://github.com/vvdotcom/Audionova
- MLX-Audio:
  https://github.com/Neywa-Labs/mlx-audio
- Kokoro:
  https://huggingface.co/hexgrad/Kokoro-82M
- Qwen3-TTS:
  https://github.com/QwenLM/Qwen3-TTS
- Whisper.cpp:
  https://github.com/ggml-org/whisper.cpp

Third-party models and libraries retain their respective licenses.

## License

MIT License. See [LICENSE](LICENSE).
