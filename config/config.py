from pathlib import Path

# Audio settings
SAMPLE_RATE = 16000
CHANNELS = 1
BLOCK_DURATION_MS = 10  # ms
BLOCKSIZE = int(SAMPLE_RATE * (BLOCK_DURATION_MS / 1000.0))
DTYPE = "float32"

# TTS settings
BASE_DIR = Path(__file__).resolve().parent.parent
LOCATION = str(BASE_DIR / "tts" / "temp")