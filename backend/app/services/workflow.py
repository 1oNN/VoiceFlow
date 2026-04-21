# backend/app/services/workflow.py
import os
import time
import pathlib
import requests
import certifi
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List, Callable, Set

from retell import Retell
from retell._base_client import APIConnectionError  # type: ignore

from .retell_utils import build_retell_client
from .whisper_utils import build_whisper_pipeline
from .file_utils import (
    parse_iso, state_file, load_state, save_state, find_audio,
    infer_call_id_from_name, write_json
)
from ..config import DATE_FMT

# --------- CANCELLATION SUPPORT ----------
def _check_cancel(cancel_flag: Callable[[], bool]):
    if cancel_flag():
        raise RuntimeError("CANCELLED_BY_USER")

def maybe_fix_ssl():
    # if SSL_CERT_FILE is set but broken, point to certifi bundle
    bad = os.environ.get("SSL_CERT_FILE")
    if bad and not pathlib.Path(bad).is_file():
        os.environ["SSL_CERT_FILE"] = certifi.where()

def download(url: str, dest: pathlib.Path, log, retries: int = 3, cancel_flag=lambda: False):
    if dest.exists():
        return
    delay = 1.0
    for i in range(retries):
        _check_cancel(cancel_flag)
        try:
            with requests.get(url, stream=True, timeout=120) as r:
                r.raise_for_status()
                with open(dest, "wb") as fp:
                    for chunk in r.iter_content(chunk_size=1 << 14):
                        _check_cancel(cancel_flag)
                        fp.write(chunk)
            return
        except Exception as exc:
            if i == retries - 1:
                raise
            log(f"Retry {i + 1} after {exc}")
            time.sleep(delay)
            delay *= 2

def dest_wav(call: Any, rec_dir: pathlib.Path) -> pathlib.Path:
    to_num = getattr(call, "to_number", "unknown")
    return rec_dir / f"{to_num}_{call.call_id}.wav"

def pages(client: Retell, limit: int, log, cancel_flag=lambda: False):
    """
    Generator yielding call objects using the official SDK.
    Falls back to v2/list-calls if `.call.list()` is not present.
    """
    # Try official SDK paging
    key = None
    while True:
        _check_cancel(cancel_flag)
        try:
            body = {"limit": limit}
            if key is not None:
                body["pagination_key"] = key
            # SDK call
            batch = client.call.list(**body)
        except AttributeError:
            # Fallback: raw endpoint using SDK's internal client
            log("SDK missing .call.list, falling back to raw POST /v2/list-calls")
            resp = client._client.post("/v2/list-calls", json={"limit": limit, "pagination_key": key})
            resp.raise_for_status()
            batch_json = resp.json()
            # The SDK constructs objects; we just return dicts here
            # To keep consistency, let's wrap them with SimpleNamespace
            from types import SimpleNamespace
            batch = [SimpleNamespace(**item) for item in batch_json]

        if not batch:
            break

        for item in batch:
            yield item

        if len(batch) < limit:
            break
        key = getattr(batch[-1], "call_id", None)

# Default full list of columns (fallback)
DEFAULT_COLS = [
    "Time","Duration_ms","Channel Type","Cost_USD","Session ID","End Reason",
    "Session Status","User Sentiment","From","To","Session Outcome",
    "E2E Latency_p50","detailed_call_summary","callback_time","user_intent_summary",
    "recording_path","Agent ID","Agent Version","Direction","Call Type",
    "End Timestamp","Transcript","Recording URL","Public Log URL",
]

def call_to_row(call, rec_dir: pathlib.Path, base: pathlib.Path, log, cancel_flag=lambda: False):
    analysis = getattr(call, "call_analysis", None)
    cost = getattr(call, "call_cost", None)
    latency = getattr(call, "latency", None)

    wav_path = "NOT_AVAILABLE"
    rec_url = getattr(call, "recording_url", None)
    if rec_url:
        dest = dest_wav(call, rec_dir)
        download(rec_url, dest, log, cancel_flag=cancel_flag)
        wav_path = str(dest.relative_to(base))

    return {
        "Time": datetime.fromtimestamp(getattr(call, "start_timestamp")/1_000, tz=timezone.utc).isoformat(),
        "Duration_ms": getattr(call, "duration_ms", None),
        "Channel Type": getattr(call, "call_type", None),
        "Cost_USD": getattr(cost, "combined_cost", None) if cost else None,
        "Session ID": getattr(call, "call_id", None),
        "End Reason": getattr(call, "disconnection_reason", None),
        "Session Status": getattr(call, "call_status", None),
        "User Sentiment": getattr(analysis, "user_sentiment", None) if analysis else None,
        "From": getattr(call, "from_number", None),
        "To": getattr(call, "to_number", None),
        "Session Outcome": getattr(analysis, "call_successful", None) if analysis else None,
        "E2E Latency_p50": getattr(latency, "e2e", None).p50 if (latency and getattr(latency, 'e2e', None)) else None,
        "detailed_call_summary": (getattr(analysis, "custom_analysis_data", {}) or {}).get("detailed_call_summary"),
        "callback_time": (getattr(analysis, "custom_analysis_data", {}) or {}).get("callback_time"),
        "user_intent_summary": (getattr(analysis, "custom_analysis_data", {}) or {}).get("user_intent_summary"),
        "recording_path": wav_path,
        "Agent ID": getattr(call, "agent_id", None),
        "Agent Version": getattr(call, "agent_version", None),
        "Direction": getattr(call, "direction", None),
        "Call Type": getattr(call, "call_type", None),
        "End Timestamp": getattr(call, "end_timestamp", None),
        "Transcript": getattr(call, "transcript", None),
        "Recording URL": getattr(call, "recording_url", None),
        "Public Log URL": getattr(call, "public_log_url", None),
    }

def infer_columns_from_calls(calls: List[Any]) -> List[str]:
    if not calls:
        return DEFAULT_COLS
    base = pathlib.Path(".")
    cols: Set[str] = set()
    for c in calls:
        row = call_to_row(c, base / "recordings", base, lambda *args: None)
        cols.update(row.keys())
    return sorted(cols)

def export_csv_only(root: pathlib.Path, calls: List[Any], selected_cols: List[str], log, cancel_flag):
    base = root / f"{datetime.now(timezone.utc).strftime(DATE_FMT)}_retell_export"
    csv_dir = base / "csv"
    rec_dir = base / "recordings"
    tr_dir = base / "transcripts"
    csv_dir.mkdir(parents=True, exist_ok=True)
    rec_dir.mkdir(parents=True, exist_ok=True)
    tr_dir.mkdir(exist_ok=True)

    csv_path = csv_dir / f"retell_calls_{datetime.now(timezone.utc).strftime(DATE_FMT)}.csv"
    rows = []
    total = len(calls)
    for idx, c in enumerate(calls, 1):
        _check_cancel(cancel_flag)
        log(f"[CSV] Row {idx}/{total}")
        rows.append(call_to_row(c, rec_dir, base, log, cancel_flag))

    import csv
    with csv_path.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=selected_cols)
        writer.writeheader()
        for r in rows:
            _check_cancel(cancel_flag)
            writer.writerow({k: r.get(k) for k in selected_cols})

    log(f"✓ CSV written with {len(rows)} rows → {csv_path}")
    return base, csv_path, rec_dir

def download_recordings(calls: List[Any], rec_dir: pathlib.Path, base: pathlib.Path, log,
                        progress_cb, cancel_flag):
    total = len(calls)
    for idx, call in enumerate(calls, 1):
        _check_cancel(cancel_flag)
        progress_cb(idx, total, "download_recordings")
        if getattr(call, "recording_url", None):
            log(f"[DL] {idx}/{total} {call.call_id}")
            dest = dest_wav(call, rec_dir)
            download(call.recording_url, dest, log, cancel_flag=cancel_flag)
    log("✓ Recordings downloaded (where available).")

def transcribe_recordings(rec_dir: pathlib.Path, log, progress_cb, cancel_flag):
    base = rec_dir.parent
    tr_dir = base / "transcripts"
    audio_files = find_audio(rec_dir)

    pending_json = base / "pending_transcriptions.json"
    failure_json = base / "transcription_failures.json"

    pending = []
    for audio in audio_files:
        txt_out = tr_dir / audio.with_suffix(".txt").name
        if not txt_out.exists():
            pending.append({
                "audio_path": str(audio.relative_to(base)),
                "transcript_path": str(txt_out.relative_to(base)),
                "call_id": infer_call_id_from_name(audio.name)
            })

    if not audio_files:
        log("No audio files found in recordings/.")
        write_json(pending_json, pending)
        return {"transcribed": 0, "skipped": 0, "failed": 0}

    if not pending:
        log("All audio files already have transcripts.")
        write_json(pending_json, [])
        return {"transcribed": 0, "skipped": len(audio_files), "failed": 0}

    pipe = build_whisper_pipeline(log=log)
    failures = []
    transcribed = 0

    for idx, item in enumerate(pending, 1):
        _check_cancel(cancel_flag)
        progress_cb(idx, len(pending), "transcribe")
        audio = base / item["audio_path"]
        out_txt = base / item["transcript_path"]
        log(f"[TR] {idx}/{len(pending)} {audio.name}")
        try:
            result = pipe(str(audio), return_timestamps=True)
            text = "".join(c["text"].strip() for c in result["chunks"] if c["text"].strip())
            out_txt.parent.mkdir(parents=True, exist_ok=True)
            out_txt.write_text(text, encoding="utf-8")
            transcribed += 1
            log("  →", out_txt.relative_to(base))
        except Exception as exc:
            log(f"  ✗ Failed {audio.name}: {exc}")
            failures.append({
                "audio_path": item["audio_path"],
                "transcript_path": item["transcript_path"],
                "call_id": item["call_id"],
                "error": str(exc),
            })

    remaining = [p for p in pending if not (base / p["transcript_path"]).exists()]
    write_json(pending_json, remaining)
    write_json(failure_json, failures)

    return {
        "transcribed": transcribed,
        "skipped": len(audio_files) - transcribed - len(failures) - len(remaining),
        "failed": len(failures),
    }

def full_workflow(
    root: pathlib.Path,
    since: Optional[datetime],
    until: Optional[datetime],
    limit: int,
    selected_cols: List[str],
    api_key: str,
    log,
    progress_cb,
    cancel_flag=lambda: False
):
    maybe_fix_ssl()
    try:
        client = build_retell_client(api_key)
        log("Fetching calls from Retell API…")
        calls_raw = list(pages(client, limit, log=log, cancel_flag=cancel_flag))
    except (APIConnectionError, Exception) as e:
        log(f"✗ Retell API error: {e}")
        return None, None, {"transcribed": 0, "skipped": 0, "failed": 0}, []

    if not calls_raw:
        log("No calls returned from API.")
        return None, None, {"transcribed": 0, "skipped": 0, "failed": 0}, []

    # Filter new & by date
    state_p = state_file(root)
    seen = load_state(state_p)

    filtered = []
    for c in calls_raw:
        _check_cancel(cancel_flag)
        cid = getattr(c, "call_id", "")
        if cid in seen:
            continue
        ts = datetime.fromtimestamp(getattr(c, "start_timestamp")/1_000, tz=timezone.utc)
        if since and ts < since:
            continue
        if until and ts >= until:
            continue
        filtered.append(c)
        seen.add(cid)

    if not filtered:
        log("No new calls within date filters.")
        save_state(state_p, seen)
        return None, None, {"transcribed": 0, "skipped": 0, "failed": 0}, []

    # Determine columns dynamically
    if not selected_cols:
        selected_cols = infer_columns_from_calls(filtered)
        log("Columns inferred dynamically:", ", ".join(selected_cols))

    # 1. CSV FIRST
    base, csv_path, rec_dir = export_csv_only(root, filtered, selected_cols, log, cancel_flag)
    save_state(state_p, seen)

    # 2. DOWNLOAD RECORDINGS
    download_recordings(filtered, rec_dir, base, log, progress_cb, cancel_flag)

    # 3. TRANSCRIBE
    stats = transcribe_recordings(rec_dir, log, progress_cb, cancel_flag)

    return base, csv_path, stats, selected_cols
