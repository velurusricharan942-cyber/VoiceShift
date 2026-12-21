import io
import numpy as np

from scipy.io.wavfile import write
from mlx_audio.tts.utils import load_model


def generate_cloned_voice(text, reference_audio, reference_text):

    model = load_model(
        "mlx-community/Qwen3-TTS-12Hz-0.6B-Base-4bit"
    )

    chunks = []
    sample_rate = 24000

    for result in model.generate(
        text=text,
        ref_audio=reference_audio,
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
        raise RuntimeError("No audio generated")

    audio = np.concatenate(chunks)

    audio = (
        np.clip(audio, -1, 1) * 32767
    ).astype(np.int16)

    buffer = io.BytesIO()
    write(buffer, sample_rate, audio)

    return buffer.getvalue()
