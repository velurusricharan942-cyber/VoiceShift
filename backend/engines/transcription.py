import subprocess
import tempfile
from pathlib import Path

from scipy.io.wavfile import read


MODEL_PATH = (
    Path(__file__).resolve().parents[2]
    / "models"
    / "ggml-base.en.bin"
)


def transcribe_audio(data):

    with tempfile.TemporaryDirectory() as folder:

        source = Path(folder) / "source_audio"
        wav = Path(folder) / "source.wav"
        output = Path(folder) / "transcript"

        source.write_bytes(data)

        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(source),
                "-t", "61",
                "-ar", "16000",
                "-ac", "1",
                "-c:a", "pcm_s16le",
                str(wav)
            ],
            check=True,
            capture_output=True,
            timeout=60
        )

        rate, samples = read(str(wav))

        if len(samples) / rate > 60:
            raise ValueError("Maximum input duration is 60 seconds")

        subprocess.run(
            [
                "whisper-cli",
                "-m", str(MODEL_PATH),
                "-f", str(wav),
                "-l", "en",
                "-ng",
                "-nt",
                "-otxt",
                "-of", str(output)
            ],
            check=True,
            capture_output=True,
            timeout=180
        )

        return output.with_suffix(".txt").read_text().strip()
