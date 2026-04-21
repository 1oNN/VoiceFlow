# AI Voice Agent Web App

A full-stack web application that integrates voice conversation capabilities using **Retell AI** for voice orchestration and **OpenAI Whisper** for speech-to-text transcription. The application features a modern Next.js frontend and a FastAPI backend with machine learning capabilities.

## Features

- 🎙️ **Voice Integration**: Powered by Retell AI for seamless voice conversation
- 🔊 **Speech-to-Text**: Local Whisper model integration (Large v3) for accurate transcription
- 💬 **Real-time Communication**: WebSocket support for live updates
- 🎨 **Modern UI**: Next.js with React and Tailwind CSS
- 🚀 **RESTful API**: FastAPI backend with async support
- 📊 **Data Management**: Export and tracking of transcriptions
- 🔐 **Secure**: Environment variable-based configuration

## Project Structure

```
.
├── backend/                      # Python FastAPI backend
│   ├── app/
│   │   ├── main.py             # FastAPI application entry point
│   │   ├── config.py           # Configuration management
│   │   ├── job_manager.py      # Job/task management
│   │   ├── services/
│   │   │   ├── retell_utils.py # Retell SDK integration
│   │   │   ├── whisper_utils.py # Whisper model utilities
│   │   │   ├── workflow.py     # Business logic workflows
│   │   │   └── file_utils.py   # File operations
│   │   └── utils/
│   │       ├── logging.py      # Logging configuration
│   │       └── sse.py          # Server-Sent Events support
│   ├── Models/
│   │   └── whisper-large-v3/  # Pre-downloaded Whisper model
│   ├── exports/                 # Generated transcription exports
│   ├── venv/                    # Python virtual environment
│   └── requirements.txt         # Python dependencies
│
├── frontend/                     # Next.js React frontend
│   ├── app/                     # Next.js app directory
│   ├── components/              # React components
│   ├── context/                 # React context providers
│   ├── hooks/                   # Custom React hooks
│   ├── lib/                     # Utility functions
│   ├── public/                  # Static assets
│   ├── package.json            # Node.js dependencies
│   ├── package-lock.json       # Dependency lock file
│   ├── next.config.js          # Next.js configuration
│   ├── tailwind.config.js      # Tailwind CSS configuration
│   └── postcss.config.js       # PostCSS configuration
│
├── README.md                    # This file
├── HOW_TO_RUN.md               # Detailed setup instructions
└── .gitignore                  # Git ignore rules

```

## Technology Stack

### Backend
- **Framework**: FastAPI 0.111.0
- **Server**: Uvicorn
- **API Integration**: Retell SDK 5.25.0
- **Speech-to-Text**: OpenAI Whisper (Large v3)
- **ML Framework**: PyTorch 2.2.2, Transformers 4.41.2
- **Async**: aiohttp, trio, WebSocket support
- **Data**: Pandas, NumPy, Scikit-learn

### Frontend
- **Framework**: Next.js 15.4.4
- **UI Library**: React 18.3.1
- **Styling**: Tailwind CSS 3.4.17
- **Linting**: ESLint

## Prerequisites

- **Python**: 3.8 or higher
- **Node.js**: 18.0 or higher
- **npm**: 9.0 or higher
- **pip**: Latest version
- **Git**: For version control
- **Retell API Key**: Required for voice integration
- **OpenAI API Key** (optional): For additional features

## Environment Configuration

The application uses environment variables for configuration. Create a `.env` file in the backend directory with:

```env
# Retell API Configuration
RETELL_API_KEY=your_retell_api_key_here

# Backend Configuration
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
DEBUG=false

# Optional: OpenAI
OPENAI_API_KEY=your_openai_key_here
```

Create a `.env.local` file in the frontend directory with:

```env
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

## Key Services

### Retell Utilities (`backend/app/services/retell_utils.py`)
Manages voice call orchestration and configuration with the Retell AI platform.

### Whisper Utilities (`backend/app/services/whisper_utils.py`)
Handles speech-to-text transcription using the local Whisper model.

### Workflow (`backend/app/services/workflow.py`)
Core business logic for processing voice calls and transcriptions.

### File Utils (`backend/app/services/file_utils.py`)
Manages file I/O, exports, and data persistence.

## API Endpoints

The backend provides RESTful endpoints for:
- Voice call management
- Transcription processing
- Data export
- Real-time updates via WebSocket

See the FastAPI auto-generated docs at `http://localhost:8000/docs` after starting the backend.

## Machine Learning Models

The application includes a pre-downloaded Whisper Large v3 model (~3GB) for local speech-to-text processing.

## Getting Started

For detailed setup and execution instructions, see [HOW_TO_RUN.md](HOW_TO_RUN.md).

### Quick Start

**Backend**:
```bash
cd backend
source venv/Scripts/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**Frontend**:
```bash
cd frontend
export NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
npm run dev
```

## Development

- **Backend Tests**: `pytest` in the backend directory
- **Code Quality**: `black` for formatting, `ruff` for linting
- **Frontend Linting**: `npm run lint`

## API Keys and Credentials

⚠️ **Important**: Never commit API keys or sensitive credentials to version control. Always use environment variables.

## Performance Considerations

- The Whisper model (~3GB) may take time to load on first use
- WebSocket connections maintain real-time communication
- Async operations improve API responsiveness

## Troubleshooting

- **Backend Connection Issues**: Ensure `NEXT_PUBLIC_BACKEND_URL` matches your backend address
- **Model Loading**: First Whisper transcription may be slower (~30-60s)
- **Port Conflicts**: Change `BACKEND_PORT` if 8000 is in use
- **Virtual Environment**: Use the venv to avoid dependency conflicts

## License

ISC

## Support

For issues or questions:
1. Check the existing export logs in `backend/exports/`
2. Review FastAPI documentation at `http://localhost:8000/docs`
3. Check logs in the backend console for detailed error messages

---

**Last Updated**: 2026-04-21
