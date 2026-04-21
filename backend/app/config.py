from pathlib import Path
import os

# Project root: retell-webapp/
ROOT_DIR = Path(__file__).resolve().parents[2]
APP_DIR = Path(__file__).resolve().parents[1]

DATE_FMT = "%Y-%m-%d"
DEFAULT_LIMIT = 250
MODEL_ID = "openai/whisper-large-v3"

# Whisper weights under backend/models
MODEL_CACHE_DIR = ROOT_DIR / "backend" / "models" / "whisper-large-v3"
MODEL_CACHE_DIR.mkdir(parents=True, exist_ok=True)

LOG_MAX_CHARS = 200_000
AUDIO_SUFFIXES = {".wav", ".mp3", ".m4a"}
WEIGHT_GLOBS = ["*.safetensors", "*.bin", "*.msgpack", "*.h5", "model.ckpt.index"]

# Optional defaults; frontend can still provide api_key
RETELL_API_KEY = os.getenv("RETELL_API_KEY", "")
EXPORT_ROOT_DEFAULT = os.getenv("EXPORT_ROOT", str((ROOT_DIR / "exports").resolve()))
