# Quick Start

## Get it running

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
echo "RETELL_API_KEY=your_key" > .env
python -m uvicorn app.main:app --reload
```

Server at http://localhost:8000

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Go to http://localhost:3000

## Use it

1. Enter your Retell API key
2. Pick which columns you want
3. Hit export
4. Watch the logs
5. Done

## With Docker

```bash
cp .env.example .env
# edit .env with your key
docker-compose up -d
```

Then http://localhost:3000

## Stuck?

- Check servers are running (8000 and 3000)
- API key needs to start with `re_`
- First Whisper run downloads a big model, be patient
