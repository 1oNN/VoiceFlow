import json, pathlib
from datetime import datetime, timezone
from typing import Optional, Any, List, Set

AUDIO_SUFFIXES = {".wav", ".mp3", ".m4a"}

def parse_iso(s: str) -> Optional[datetime]:
    s = s.strip()
    if not s:
        return None
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)

def state_file(root: pathlib.Path) -> pathlib.Path:
    return root / "processed_ids.json"

def load_state(path: pathlib.Path) -> Set[str]:
    if path.exists():
        return set(json.loads(path.read_text()))
    return set()

def save_state(path: pathlib.Path, ids: Set[str]):
    path.write_text(json.dumps(sorted(ids), indent=2))

def find_audio(p: pathlib.Path) -> List[pathlib.Path]:
    return sorted(q for q in p.rglob("*") if q.suffix.lower() in AUDIO_SUFFIXES and q.is_file())

def infer_call_id_from_name(name: str) -> Optional[str]:
    if "_call_" in name:
        return name.split("_call_")[-1].split(".")[0]
    base = pathlib.Path(name).stem
    parts = base.split("_")
    return parts[-1] if parts else None

def write_json(path: pathlib.Path, data: Any):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
