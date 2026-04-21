"""
Whisper helpers – v2
• GPU if compatible, else silent CPU fallback
• One‑time model download to backend/models/whisper‑large‑v3
"""

from __future__ import annotations
import pathlib, shutil
from typing import Callable
import torch
from transformers import (
    AutoModelForSpeechSeq2Seq,
    AutoProcessor,
    pipeline as hf_pipeline,
)
from huggingface_hub import snapshot_download
from ..config import MODEL_ID, MODEL_CACHE_DIR, WEIGHT_GLOBS

# --------------------------------------------------------------------------- #
# Utility helpers
# --------------------------------------------------------------------------- #

def _weights_exist(path: pathlib.Path) -> bool:
    for pattern in WEIGHT_GLOBS:
        if next(path.glob(pattern), None):
            return True
    return False


def ensure_model_cached(log: Callable = lambda *_: None) -> pathlib.Path:
    """
    Downloads Whisper Large‑v3 weights once into backend/models/…
    Detects corrupted caches and re‑downloads automatically.
    """
    if MODEL_CACHE_DIR.exists() and _weights_exist(MODEL_CACHE_DIR):
        log("Whisper model already cached – skipping download.")
        return MODEL_CACHE_DIR

    if MODEL_CACHE_DIR.exists():  # but missing weights → wipe
        log("Model cache found but no weight files. Re‑downloading …")
        shutil.rmtree(MODEL_CACHE_DIR, ignore_errors=True)

    class _LogTqdm(snapshot_download.tqdm_cls):  # type: ignore
        _log_cb = staticmethod(log)
        def update(self, n=1):                      # pylint: disable=invalid-overridden-method
            super().update(n)
            if self.total:
                pct = int(self.n / self.total * 100)
                if pct % 5 == 0:                    # every 5 %
                    self._log_cb(f"[MODEL] {pct}% ({self.n}/{self.total})")

    log("Downloading Whisper‑large‑v3 (~2.9 GB) …")
    snapshot_download(
        MODEL_ID,
        local_dir=str(MODEL_CACHE_DIR),
        local_dir_use_symlinks=False,
        resume_download=True,
        allow_patterns=[
            "*.json", "*.txt", "*.model", "*.bin",
            "*.safetensors", "*.h5", "*.msgpack", "*.index"
        ],
        tqdm_class=_LogTqdm,
    )
    if not _weights_exist(MODEL_CACHE_DIR):
        raise RuntimeError("Model download ended but weight files missing.")

    log(f"✓ Model cached at {MODEL_CACHE_DIR}")
    return MODEL_CACHE_DIR


def _pick_device(log: Callable) -> tuple[int, torch.dtype]:
    """Return (device_idx, dtype). Silently falls back to CPU on any CUDA issue."""
    if not torch.cuda.is_available():
        log("[GPU] CUDA not detected → using CPU")
        return -1, torch.float32
    try:
        # quick, forces CUDA context ‑ if unsupported, will raise
        torch.cuda.get_device_name(0)
        return 0, torch.float16
    except Exception as exc:                        # pylint: disable=broad-except
        log(f"[GPU] CUDA failed ({exc}) → CPU fallback")
        return -1, torch.float32

# --------------------------------------------------------------------------- #
# Public entry
# --------------------------------------------------------------------------- #

def build_whisper_pipeline(batch_size: int = 8,
                           log: Callable = lambda *_: None):
    """
    Return a Hugging‑Face pipeline ready for transcription.
    Automatically chooses GPU if compatible; otherwise CPU.
    """

    model_path = ensure_model_cached(log)
    device_idx, dtype = _pick_device(log)

    log(f"Loading Whisper ({'GPU' if device_idx >= 0 else 'CPU'}) …")
    model = AutoModelForSpeechSeq2Seq.from_pretrained(
        model_path,
        torch_dtype=dtype,
        low_cpu_mem_usage=True,
    ).to(device_idx if device_idx >= 0 else "cpu")

    processor = AutoProcessor.from_pretrained(model_path)

    return hf_pipeline(
        "automatic-speech-recognition",
        model=model,
        tokenizer=processor.tokenizer,
        feature_extractor=processor.feature_extractor,
        chunk_length_s=None,            # full‑context
        batch_size=batch_size,
        device=device_idx,
        torch_dtype=dtype,
        generate_kwargs={"no_repeat_ngram_size": 3},
    )
