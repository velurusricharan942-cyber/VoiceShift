from pathlib import Path

import numpy as np
from scipy.io.wavfile import write
from mlx_audio.tts.utils import load_model


print("Starting VoiceShift voice cloning engine...")

model = load_model(
    "mlx-community/Qwen3-TTS-12Hz-0.6B-Base-4bit"
)

print("Voice cloning model loaded.")

reference_text = (
    "Hello, my name is Charan. "
    "I am developing VoiceShift, an artificial "
    "intelligence application for voice "
    "generation and transformation."
)

target_text = (
    "This is my artificial intelligence generated voice. "
    "VoiceShift is running locally on my MacBook."
)

chunks = []
sample_rate = 24000

print("Generating cloned voice...")

for result in model.generate(
    text=target_text,
    ref_audio="uploads/reference.wav",
    ref_text=reference_text
):
    chunks.append(
        np.asarray(
            result.audio,
            dtype=np.float32
        ).reshape(-1)
    )

    sample_rate = result.sample_rate

if not chunks:
    raise RuntimeError("No cloned audio generated.")

audio = np.concatenate(chunks)

audio = (
    np.clip(audio, -1, 1) * 32767
).astype(np.int16)

output = Path("outputs/cloned_voice.wav")

output.parent.mkdir(exist_ok=True)

write(str(output), sample_rate, audio)

print("Voice cloning successful!")
print(f"Saved to: {output}")
