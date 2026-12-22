from pathlib import Path

import numpy as np
from scipy.io.wavfile import write
from mlx_audio.tts.utils import load_model

print("Starting VoiceShift AI Engine...")

model = load_model(
    "mlx-community/Kokoro-82M-bf16"
)

print("Model loaded successfully.")
print("Generating voice...")

results = model.generate(
    text="Welcome to VoiceShift. Your voice, reimagined.",
    voice="af_heart",
    speed=1.0,
    lang_code="a"
)

audio_chunks = []
sample_rate = 24000

for result in results:
    audio_chunks.append(
        np.asarray(result.audio, dtype=np.float32).reshape(-1)
    )
    sample_rate = result.sample_rate

if not audio_chunks:
    raise RuntimeError("No audio was generated.")

audio = np.concatenate(audio_chunks)
audio = (np.clip(audio, -1, 1) * 32767).astype(np.int16)

output = Path("outputs/voiceshift_test.wav")
output.parent.mkdir(exist_ok=True)

write(str(output), sample_rate, audio)

print("Voice generation successful!")
print(f"Audio saved to: {output}")
