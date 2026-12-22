import logging

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field

from backend.engines.tts import tts_engine, VOICES


app = FastAPI(
    title="VoiceShift API",
    description="On-device AI voice generation engine",
    version="0.1.0"
)

logger = logging.getLogger("voiceshift")


class SpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=1000)
    voice: str = "af_heart"
    speed: float = Field(default=1.0, ge=0.5, le=2.0)


@app.get("/")
def home():
    return {
        "project": "VoiceShift",
        "version": "0.1.0",
        "status": "running"
    }


@app.get("/api/health")
def health():
    return {
        "status": "healthy",
        "model_loaded": tts_engine.model is not None
    }


@app.get("/api/voices")
def voices():
    return [
        {"id": voice_id, "name": name}
        for voice_id, name in VOICES.items()
    ]


@app.post("/api/tts")
def generate_speech(request: SpeechRequest):

    if request.voice not in VOICES:
        raise HTTPException(
            status_code=400,
            detail="Invalid voice selected"
        )

    if not request.text.strip():
        raise HTTPException(
            status_code=400,
            detail="Text cannot be empty"
        )

    try:
        audio = tts_engine.generate(
            request.text.strip(),
            request.voice,
            request.speed
        )

        return Response(
            content=audio,
            media_type="audio/wav",
            headers={
                "Content-Disposition":
                    'attachment; filename="voiceshift.wav"'
            }
        )

    except Exception:
        logger.exception("Voice generation failed")

        raise HTTPException(
            status_code=500,
            detail="Voice generation failed"
        )


import gc
import tempfile
import subprocess
from pathlib import Path

import mlx.core as mx

from fastapi import UploadFile, File, Form
from scipy.io.wavfile import read
from backend.engines.cloning import generate_cloned_voice


@app.post(
    "/api/clone",
    response_class=Response,
    responses={200: {"content": {"audio/wav": {}}}}
)
def clone_voice(
    reference: UploadFile = File(...),
    reference_text: str = Form(...),
    text: str = Form(...),
    consent: bool = Form(...)
):

    if not consent:
        raise HTTPException(
            status_code=400,
            detail="Voice owner consent is required"
        )

    if not text.strip() or len(text) > 1000:
        raise HTTPException(
            status_code=400,
            detail="Invalid target text"
        )

    if not reference_text.strip() or len(reference_text) > 1000:
        raise HTTPException(
            status_code=400,
            detail="Reference transcript is required"
        )

    data = reference.file.read(15 * 1024 * 1024 + 1)

    if not data or len(data) > 15 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="Upload an audio file under 15 MB"
        )

    with tempfile.TemporaryDirectory() as folder:

        source = Path(folder) / "reference_audio"
        wav = Path(folder) / "reference.wav"

        source.write_bytes(data)

        try:
            subprocess.run(
                [
                    "ffmpeg", "-y",
                    "-i", str(source),
                    "-t", "31",
                    "-ac", "1",
                    "-ar", "24000",
                    "-c:a", "pcm_s16le",
                    str(wav)
                ],
                check=True,
                capture_output=True,
                timeout=60
            )
        except (subprocess.SubprocessError, OSError):
            raise HTTPException(
                status_code=400,
                detail="Invalid audio file"
            )

        rate, samples = read(str(wav))

        if not 3 <= len(samples) / rate <= 30:
            raise HTTPException(
                status_code=400,
                detail="Use a reference recording of 3 to 30 seconds"
            )

        with tts_engine.lock:

            tts_engine.model = None
            gc.collect()
            mx.clear_cache()

            try:
                audio = generate_cloned_voice(
                    text,
                    str(wav),
                    reference_text
                )
            except Exception:
                logger.exception("Voice cloning failed")
                raise HTTPException(
                    status_code=500,
                    detail="Voice cloning failed"
                )
            finally:
                gc.collect()
                mx.clear_cache()

        return Response(
            content=audio,
            media_type="audio/wav",
            headers={
                "Content-Disposition":
                    'attachment; filename="voiceshift_clone.wav"'
            }
        )


from backend.engines.transcription import transcribe_audio


@app.post(
    "/api/transform",
    response_class=Response,
    responses={200: {"content": {"audio/wav": {}}}}
)
def transform_voice(
    audio: UploadFile = File(...),
    voice: str = Form("am_adam"),
    speed: float = Form(1.0, ge=0.5, le=2.0),
    reference: UploadFile | None = File(None),
    reference_text: str = Form(""),
    consent: bool = Form(False)
):

    if reference is not None and not consent:
        raise HTTPException(
            status_code=400,
            detail="Target voice owner consent is required"
        )

    if reference is None and voice not in VOICES:
        raise HTTPException(
            status_code=400,
            detail="Invalid target voice"
        )

    data = audio.file.read(15 * 1024 * 1024 + 1)

    if not data or len(data) > 15 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="Upload an audio file under 15 MB"
        )

    try:
        with tts_engine.lock:
            transcript = transcribe_audio(data)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        logger.exception("Transcription failed")
        raise HTTPException(
            status_code=500,
            detail="Audio transcription failed"
        )

    if not transcript or len(transcript) > 1000:
        raise HTTPException(
            status_code=400,
            detail="No speech detected or transcript too long"
        )

    if reference is not None:
        response = clone_voice(
            reference=reference,
            reference_text=reference_text,
            text=transcript,
            consent=consent
        )
    else:
        response = generate_speech(
            SpeechRequest(
                text=transcript,
                voice=voice,
                speed=speed
            )
        )

    response.headers["Content-Disposition"] = (
        'attachment; filename="voiceshift_transformed.wav"'
    )

    return response
