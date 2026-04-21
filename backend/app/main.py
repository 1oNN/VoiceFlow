# backend/app/main.py
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from starlette.responses import FileResponse, JSONResponse
from typing import List, Optional

from .job_manager import start_job, jobs, cancel_job
from .utils.sse import sse_response, sse_generator
from .services.workflow import infer_columns_from_calls, DEFAULT_COLS, pages
from .services.retell_utils import build_retell_client
from .config import EXPORT_ROOT_DEFAULT, RETELL_API_KEY

app = FastAPI(title="Retell Export + Transcribe API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten for prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ExportRequest(BaseModel):
    export_root: str = Field(EXPORT_ROOT_DEFAULT, description="Server path to save exports")
    since_iso: Optional[str] = None
    until_iso: Optional[str] = None
    limit: int = Field(250, ge=1, le=1000)
    selected_columns: Optional[List[str]] = None
    api_key: Optional[str] = None

@app.get("/api/columns")
def get_columns(api_key: Optional[str] = None):
    """
    Returns dynamic columns inferred from the user's first call (if any).
    Falls back to DEFAULT_COLS when nothing returned.
    """
    key = api_key or RETELL_API_KEY
    if not key:
        # No key -> can't call API, just return default
        return {"columns": DEFAULT_COLS, "from_api": False}

    try:
        client = build_retell_client(key)
        # fetch just 1 call
        first = None
        for c in pages(client, 1, log=lambda *a, **k: None):
            first = c
            break
        if first is None:
            return {"columns": DEFAULT_COLS, "from_api": False}
        cols = infer_columns_from_calls([first])
        return {"columns": cols, "from_api": True}
    except Exception as e:
        # On error, not fatal
        return {"columns": DEFAULT_COLS, "from_api": False, "error": str(e)}

@app.post("/api/run")
def run(payload: ExportRequest):
    api_key = payload.api_key or RETELL_API_KEY
    if not api_key:
        raise HTTPException(400, "RETELL_API_KEY missing.")

    job_id = start_job(
        payload.export_root,
        payload.since_iso or "",
        payload.until_iso or "",
        payload.limit,
        payload.selected_columns or [],
        api_key,
    )
    return {"job_id": job_id}

@app.post("/api/cancel/{job_id}")
def cancel(job_id: str):
    if job_id not in jobs:
        raise HTTPException(404, "Job not found.")
    if jobs[job_id]["done"]:
        return {"cancelled": False, "reason": "Already finished"}
    cancel_job(job_id)
    return {"cancelled": True}

@app.get("/api/progress/{job_id}")
def progress(job_id: str):
    if job_id not in jobs:
        raise HTTPException(404, "Job not found.")
    return {"job_id": job_id, **jobs[job_id]["progress"]}

@app.get("/api/logs/{job_id}")
def logs(job_id: str, request: Request):
    if job_id not in jobs:
        raise HTTPException(404, "Job not found.")
    logbuf = jobs[job_id]["log"]
    async def generator():
        async for chunk in sse_generator(request, logbuf):
            yield chunk
    return sse_response(generator)

@app.get("/api/summary/{job_id}")
def summary(job_id: str):
    if job_id not in jobs:
        raise HTTPException(404, "Job not found.")
    if not jobs[job_id]["done"]:
        return JSONResponse({"detail": "Job not finished"}, status_code=400)
    return {"job_id": job_id, **jobs[job_id]["summary"]}

@app.get("/api/file")
def serve_file(path: str):
    return FileResponse(path)
