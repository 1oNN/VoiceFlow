# Retell Exporter

Export voice calls from Retell and transcribe them locally using Whisper.

**Why local:** call audio is the most sensitive artifact a voice agent produces. Transcription
runs on your machine (Whisper large-v3, GPU-accelerated when available) and never crosses
another trust boundary.
**How:** async export jobs with live progress and logs streamed over SSE; one
`docker-compose up` runs the FastAPI backend and Next.js frontend.
**Scale:** built for full-history exports, not samples — a single run pages through your
entire Retell account, 2,100+ calls or everything you've ever recorded.

**Full case study:** https://hammadahmad.co.uk/projects/voiceflow

## Setup

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

Create a `.env` file with your Retell API key:
```
RETELL_API_KEY=your_key_here
EXPORT_ROOT=./exports
```

Run the server:
```bash
python -m uvicorn app.main:app --reload
```

Backend will be at `http://localhost:8000`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend will be at `http://localhost:3000`

## How it works

1. Paste your Retell API key in the UI
2. Select which columns you want to export
3. Optionally filter by date range
4. Click export and it'll page through every call in your Retell account
5. Downloads audio and runs Whisper transcription locally
6. Exports everything to a JSON file

The whole thing runs async so you can watch progress in real-time.

### Scale

There's no ceiling on how many calls a single run handles. The exporter follows Retell's
pagination keys until the account is exhausted, so a 2,100+ call history exports in one
job — as does a 20,000 call history. The practical limit is wall-clock time: transcription
is the slow part (see [Notes](#notes)), not fetching.

Narrow the workload with the date-range filter if you only want a slice.

## API

### GET `/api/columns`
Get available columns from first call metadata. Pass API key as query param.

### POST `/api/run`
Start an export job. This exports **all** matching calls; `limit` is the per-request page
size (1-1000, default 250), not a cap on the total. Send:
```json
{
  "export_root": "./exports",
  "since_iso": "2024-01-01T00:00:00Z",
  "until_iso": "2024-12-31T23:59:59Z",
  "limit": 250,
  "selected_columns": ["call_id", "to_number"],
  "api_key": "your_key"
}
```

Returns:
```json
{
  "job_id": "uuid",
  "status": "running"
}
```

### GET `/api/progress/{job_id}`
Check job progress.

### GET `/api/summary/{job_id}`
Get results when done.

### GET `/api/logs/{job_id}`
Stream logs via SSE.

### POST `/api/cancel/{job_id}`
Stop a running job. Useful for aborting a full-history export partway through.

## Structure

```
backend/
├── app/
│   ├── main.py           # FastAPI app
│   ├── job_manager.py    # Handle async jobs
│   ├── services/
│   │   ├── workflow.py          # Main logic
│   │   ├── retell_utils.py      # Retell SDK
│   │   ├── whisper_utils.py     # Transcription
│   │   └── file_utils.py        # File handling
│   └── utils/
│       └── sse.py        # Server-sent events
└── requirements.txt

frontend/
├── app/
│   ├── page.jsx
│   └── layout.jsx
├── components/
├── lib/
└── package.json
```

## Environment

```
RETELL_API_KEY     - Your API key
EXPORT_ROOT        - Where to save exports (default: ./exports)
LOG_LEVEL          - DEBUG, INFO, WARNING, ERROR
WHISPER_MODEL      - Which Whisper model (default: large-v3)
WORKERS            - Uvicorn workers (default: 1)
```

## Docker

```bash
docker-compose up -d
```

Access at `http://localhost:3000`

## Notes

- Whisper model downloads on first run (~3GB)
- Transcription takes a while - 5-10 min per hour of audio on CPU
- Model is cached after first download
- Uses GPU if available (much faster)
- Large exports are long-running by nature: at 2,100+ calls, plan for an overnight run on
  CPU. Progress and logs stream the whole time, and the job can be cancelled mid-run.

## Troubleshooting

**"Connection refused"** - Make sure both servers are running on correct ports

**"Invalid API key"** - Check your key is valid and has API access enabled

**"Whisper stuck downloading"** - First run downloads the model. Give it time or download manually:
```bash
python -c "from transformers import pipeline; pipeline('automatic-speech-recognition', model='openai/whisper-large-v3')"
```

**"Out of memory"** - Try exporting fewer calls at once or add more RAM

## License

ISC
