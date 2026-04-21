# backend/app/job_manager.py
import uuid, threading, pathlib
from typing import Dict, Any, List
from .utils.logging import LogBuffer
from .services.workflow import full_workflow
from .services.file_utils import parse_iso
from .config import EXPORT_ROOT_DEFAULT

jobs: Dict[str, Dict[str, Any]] = {}

def run_workflow(job_id, export_root, since_iso, until_iso, limit, selected_cols, api_key):
    job = jobs[job_id]
    log = job["log"].log

    def progress_cb(current, total, stage):
        job["progress"] = {
            "current": current,
            "total": total,
            "percent": (current/total*100 if total else 0),
            "stage": stage
        }

    cancel_flag = lambda: job.get("cancel", False)

    root = pathlib.Path(export_root or EXPORT_ROOT_DEFAULT).resolve()
    root.mkdir(parents=True, exist_ok=True)
    since = parse_iso(since_iso) if since_iso else None
    until = parse_iso(until_iso) if until_iso else None

    try:
        base, csv_path, stats, _cols = full_workflow(
            root, since, until, limit, selected_cols, api_key,
            log, progress_cb, cancel_flag=cancel_flag
        )
        if base:
            (base / "run.log").write_text(job["log"].all_text(), encoding="utf-8")

        if job.get("cancel"):
            log("Job was cancelled by user.")
        job["summary"] = {
            "csv_path": str(csv_path) if csv_path else None,
            "stats": stats,
            "log_file": str((base / "run.log") if base else ""),
            "pending_file": str((base / "pending_transcriptions.json") if base else ""),
            "failure_file": str((base / "transcription_failures.json") if base else ""),
        }
    except RuntimeError as e:
        if str(e) == "CANCELLED_BY_USER":
            log("Job cancelled.")
            job["summary"] = {"cancelled": True}
        else:
            log(f"Runtime error: {e}")
            job["summary"] = {"error": str(e)}
    except Exception as exc:
        log(f"Error: {exc}")
        job["summary"] = {"error": str(exc)}
    finally:
        job["done"] = True

def start_job(export_root: str, since_iso: str, until_iso: str, limit: int, selected_cols: List[str], api_key: str) -> str:
    job_id = str(uuid.uuid4())
    jobs[job_id] = {
        "log": LogBuffer(),
        "progress": {"percent": 0, "stage": "queue", "current": 0, "total": 0},
        "summary": {},
        "done": False,
        "cancel": False
    }
    thread = threading.Thread(
        target=run_workflow,
        args=(job_id, export_root, since_iso or "", until_iso or "", limit, selected_cols or [], api_key),
        daemon=True
    )
    jobs[job_id]["thread"] = thread
    thread.start()
    return job_id

def cancel_job(job_id: str) -> bool:
    if job_id not in jobs:
        return False
    jobs[job_id]["cancel"] = True
    return True
