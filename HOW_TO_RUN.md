# How to Run - AI Voice Agent Web App

This guide provides step-by-step instructions to set up and run the full-stack application locally.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Backend Setup](#backend-setup)
3. [Frontend Setup](#frontend-setup)
4. [Running the Application](#running-the-application)
5. [Accessing the Application](#accessing-the-application)
6. [Stopping the Application](#stopping-the-application)
7. [Troubleshooting](#troubleshooting)
8. [Development Workflow](#development-workflow)

---

## Prerequisites

### System Requirements
- **OS**: Windows, macOS, or Linux
- **Python**: 3.8+ (verify with `python --version`)
- **Node.js**: 18.0+ (verify with `node --version`)
- **npm**: 9.0+ (verify with `npm --version`)

### Required Keys
- **Retell API Key**: Obtain from [Retell AI Dashboard](https://retell.ai)
- **OpenAI API Key** (optional): For enhanced features

### Verify Installation
```bash
python --version    # Should show 3.8+
node --version      # Should show 18.0+
npm --version       # Should show 9.0+
pip --version       # Should show latest
```

---

## Backend Setup

### Step 1: Navigate to Backend Directory
```bash
cd backend
```

### Step 2: Create and Activate Virtual Environment

**Windows (PowerShell)**:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt)**:
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**macOS/Linux**:
```bash
python -m venv venv
source venv/bin/activate
```

### Step 3: Install Python Dependencies
```bash
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

This installs:
- **FastAPI**: Web framework
- **Uvicorn**: ASGI server
- **Retell SDK**: Voice integration
- **PyTorch & Transformers**: Machine learning
- **Whisper**: Speech-to-text
- **Additional utilities**: Data processing, async support, testing

**Installation Time**: ~3-5 minutes (depends on internet speed)

### Step 4: Create Environment Configuration

Create `backend/.env` file:
```env
# Retell API Configuration
RETELL_API_KEY=your_retell_api_key_here

# Backend Server Configuration
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000

# Optional
DEBUG=false
OPENAI_API_KEY=your_openai_key_here
```

**Important**: Replace `your_retell_api_key_here` with your actual Retell API key.

### Step 5: Verify Backend Setup

Test that dependencies are installed:
```bash
python -c "import fastapi; import transformers; print('✓ Dependencies OK')"
```

---

## Frontend Setup

### Step 1: Navigate to Frontend Directory
```bash
cd frontend
```

### Step 2: Install Node.js Dependencies
```bash
npm install
```

**Installation Time**: ~1-2 minutes

### Step 3: Create Environment Configuration

Create `frontend/.env.local` file:
```env
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

This tells the frontend where the backend API is running.

### Step 4: Verify Frontend Setup

Test that dependencies are installed:
```bash
npm list next react react-dom
```

---

## Running the Application

The application requires **two terminal windows** (or tabs) running simultaneously.

### Terminal 1: Start Backend Server

```bash
# Navigate to backend
cd backend

# Activate virtual environment (if not already active)
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# macOS/Linux:
source venv/bin/activate

# Start FastAPI server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**Expected Output**:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started server process [1234]
INFO:     Waiting for application startup.
```

### Terminal 2: Start Frontend Dev Server

```bash
# Navigate to frontend
cd frontend

# Start Next.js development server
npm run dev
```

**Expected Output**:
```
> retell-web-next@1.1.0 dev
> next dev

▲ Next.js 15.4.4

✔ ready - started server on 0.0.0.0:3000, url: http://localhost:3000
```

---

## Accessing the Application

### Frontend
- **URL**: http://localhost:3000
- Open in your web browser
- You should see the Voice Agent interface

### Backend API Documentation
- **URL**: http://localhost:8000/docs
- Interactive Swagger UI for testing API endpoints
- Auto-generated from FastAPI

### Backend API (Raw)
- **Base URL**: http://localhost:8000
- All endpoints available for direct requests

---

## Stopping the Application

### To Stop Backend
Press `CTRL+C` in the backend terminal

### To Stop Frontend
Press `CTRL+C` in the frontend terminal

---

## Troubleshooting

### Backend Issues

#### Error: "ModuleNotFoundError: No module named 'fastapi'"
**Solution**: Ensure virtual environment is activated
```bash
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# macOS/Linux:
source venv/bin/activate
```

#### Error: "Port 8000 is already in use"
**Solution**: Change the port in the command
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
# Then update NEXT_PUBLIC_BACKEND_URL=http://localhost:8001
```

#### Error: "RETELL_API_KEY not found"
**Solution**: Verify `.env` file exists in backend directory with correct key

#### Whisper Model Loading Takes Too Long
**Normal Behavior**: First transcription may take 30-60 seconds as the model loads from disk
- Subsequent transcriptions are faster (~3-10 seconds)
- Model is ~3GB and stored in `backend/Models/whisper-large-v3/`

### Frontend Issues

#### Error: "ENOENT: no such file or directory"
**Solution**: Ensure you're in the frontend directory and run `npm install`
```bash
cd frontend
npm install
```

#### Frontend Cannot Connect to Backend
**Solution**: Verify backend is running and check `.env.local`
```bash
# Check backend is running
curl http://localhost:8000/docs

# Verify .env.local content
cat .env.local
# Should show: NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

#### Port 3000 Already in Use
**Solution**: Kill the existing process or use a different port
```bash
# Use a different port:
npm run dev -- -p 3001
# Then access at http://localhost:3001
```

### Common Issues

#### Changes Not Reflecting
- **Backend**: File watcher should auto-reload (check for errors in terminal)
- **Frontend**: Hard refresh browser with `CTRL+SHIFT+R`
- **Both**: Clear `.next` cache in frontend if needed

#### API Returns 404
- Verify backend server is running
- Check endpoint URL is correct
- Check browser console for actual request URL

#### Slow Performance
- Check if Whisper model is loading
- Monitor CPU/RAM usage
- Consider restarting both servers

---

## Development Workflow

### Making Backend Changes

1. Edit files in `backend/app/`
2. Backend auto-reloads with `--reload` flag
3. Check console for any errors
4. Test with API docs: `http://localhost:8000/docs`

### Making Frontend Changes

1. Edit files in `frontend/`
2. Next.js hot-reloads automatically
3. Refresh browser if needed
4. Check browser console for errors

### Code Quality

**Backend**:
```bash
# Format code
black backend/app/

# Lint code
ruff check backend/app/

# Run tests
pytest backend/
```

**Frontend**:
```bash
# Lint frontend
npm run lint
```

### Database/Exports

Transcriptions and exports are saved to:
- `backend/exports/` - Timestamped transcription files
- `backend/Models/` - Local ML models

These directories are safe to delete (they'll be recreated), but don't commit them to Git.

---

## Advanced Configuration

### Custom Backend Port
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

### Production Mode (Backend)
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
# Remove --reload flag
```

### Production Build (Frontend)
```bash
npm run build
npm start
```

### Debug Mode
```bash
# Backend with debug logging
export DEBUG=true
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --log-level debug
```

---

## Performance Tips

1. **First Launch**: Whisper model (~3GB) downloads on first transcription
2. **Keep Terminals Open**: Don't minimize terminals while running
3. **Use Chrome/Firefox**: Better dev tools and debugging
4. **Monitor Resources**: Watch CPU/RAM during transcription

---

## Next Steps

1. ✅ Start both servers
2. ✅ Access http://localhost:3000
3. ✅ Review API docs at http://localhost:8000/docs
4. ✅ Test voice features with your Retell API key
5. ✅ Check backend exports in `backend/exports/`

---

## Getting Help

- **FastAPI Docs**: http://localhost:8000/docs (when running)
- **Next.js Docs**: https://nextjs.org/docs
- **Retell AI Docs**: https://retell.ai/docs
- **Check existing exports**: `backend/exports/` for logs

---

**Last Updated**: 2026-04-21
