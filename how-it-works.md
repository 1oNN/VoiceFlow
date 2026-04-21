# How It Works

## Overview

There's a Next.js frontend that lets you configure exports and watch progress. The FastAPI backend does the actual work - fetches calls from Retell, downloads audio, runs Whisper, and exports JSON.

## The Flow

User submits export request
    ↓
Backend creates a job and starts processing async
    ↓
Fetches calls from Retell API (paginated, 250 at a time)
    ↓
For each call, downloads the audio file
    ↓
Runs Whisper to transcribe each audio
    ↓
Combines everything into JSON and saves to disk
    ↓
Frontend watches progress via polling and SSE logs

## Backend Architecture

**main.py** - FastAPI server with basic routes. Mostly just endpoints that talk to job_manager.

**job_manager.py** - Manages the async jobs. Stores state about what's running and where we are in the process. You can query it for progress updates.

**workflow.py** - The actual logic. Has functions to:
- Paginate through Retell calls
- Download audio files with retries
- Figure out what columns are available by looking at first call
- Run the whole export pipeline

**retell_utils.py** - Just wraps the Retell SDK. Nothing fancy.

**whisper_utils.py** - Loads the Whisper model and transcribes audio.

**sse.py** - Sends logs to the frontend as they happen using Server-Sent Events.

## Frontend

**page.jsx** - Main UI. Manages state for columns, selected columns, date range, limit. Calls the backend API to start jobs, polls for progress, subscribes to logs.

**Components** - ColumnPicker shows available columns, ProgressPanel shows progress bar, LogViewer shows the logs, Toast for notifications.

## API Calls

Frontend → GET /api/columns
    Backend fetches first call from Retell, figures out what fields exist, returns list

Frontend → POST /api/run
    Backend creates job, returns job_id immediately
    Backend starts processing in background

Frontend → GET /api/progress/{job_id}
    Returns {stage, percent, current, total}

Frontend → GET /api/logs/{job_id}
    Opens SSE connection, gets log lines as they're generated

## Export Format

Output is a JSON array with one object per call:

```json
[
  {
    "call_id": "uuid",
    "to_number": "+1-555-1234",
    "duration_ms": 45000,
    "transcript": "Hello, how can I help?",
    ... other selected columns ...
  }
]
```

## Error Handling

- Retell API fails → retry a few times, skip that batch, continue
- Audio download fails → retry with backoff, skip if still fails, keep going
- Whisper crashes → log it and move on
- User cancels → sets a flag, workflow checks it and stops gracefully

## Performance

Whisper bottleneck is transcription. On CPU it's slow (5-10 min per hour of audio). GPU is much faster if you have it.

Retell API is paged so we don't load everything into memory at once. Memory stays reasonable even for large exports.

## Security Notes

API key stored in browser localStorage. Not sent anywhere except to this backend and Retell API. User is responsible for keeping it safe.

CORS is wide open (allow all origins) - fine for local dev but should be restricted for production.

SSL cert handling is automatic using certifi if needed.

## Deployment

Docker image builds with both services. Can run locally or in cloud (AWS, GCP, Heroku, etc).

Environment variables control config - API key, export directory, log level, etc.

See DEPLOYMENT.md for specific cloud instructions.
