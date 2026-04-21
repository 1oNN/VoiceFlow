# Deployment

## Docker

```bash
docker build -t retell-exporter:1.0 .
docker run -p 8000:8000 -p 3000:3000 -e RETELL_API_KEY=your_key retell-exporter:1.0
```

Or use docker-compose:
```bash
docker-compose up -d
```

## Heroku

```bash
heroku create retell-exporter
heroku config:set RETELL_API_KEY=your_key
git push heroku main
```

## AWS ECS

Build image and push to ECR, then create a task definition pointing to it. Needs:
- Container port 8000 and 3000
- 2GB memory minimum
- Environment variables for RETELL_API_KEY and EXPORT_ROOT

## GCP Cloud Run

```bash
gcloud builds submit --tag gcr.io/YOUR_PROJECT/retell-exporter
gcloud run deploy retell-exporter \
  --image gcr.io/YOUR_PROJECT/retell-exporter \
  --platform managed \
  --region us-central1 \
  --set-env-vars RETELL_API_KEY=your_key \
  --memory 2Gi
```

## Azure Container Instances

```bash
az container create \
  --resource-group myGroup \
  --name retell-exporter \
  --image retellexporter.azurecr.io/retell-exporter:1.0 \
  --environment-variables RETELL_API_KEY=your_key
```

## Environment Variables

```
RETELL_API_KEY   - Your Retell API key (required)
EXPORT_ROOT      - Where to save files (default: ./exports)
LOG_LEVEL        - DEBUG/INFO/WARNING/ERROR (default: INFO)
WORKERS          - How many workers (default: 1)
```

## Notes

- Model downloads on first run (~3GB)
- Needs at least 2GB RAM
- GPU helps with transcription speed
- CORS is open - restrict it in production
