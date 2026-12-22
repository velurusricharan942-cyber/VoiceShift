import io
import threading
import numpy as np

from scipy.io.wavfile import write
from mlx_audio.tts.utils import load_model


VOICES = {
    "af_heart": "Heart",
    "af_bella": "Bella",
    "af_sky": "Sky",
    "am_adam": "Adam",
    "am_echo": "Echo",
    "bf_emma": "Emma",
    "bm_george": "George"
}


class VoiceShiftTTS:

    def __init__(self):
        self.model = None
        self.lock = threading.Lock()

    def generate(self, text, voice="af_heart", speed=1.0):

        with self.lock:

            if self.model is None:
                print("Loading VoiceShift TTS engine...")

                self.model = load_model(
                    "mlx-community/Kokoro-82M-bf16"
                )

            chunks = []
            sample_rate = 24000

            language = "b" if voice.startswith("b") else "a"

            for result in self.model.generate(
                text=text,
                voice=voice,
                speed=speed,
                lang_code=language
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


tts_engine = VoiceShiftTTS()
