# Docker Infrastructure

Docker Compose setup for running the full LLMOps Farsi stack locally.

## Services

- **postgres**: PostgreSQL 16 database
- **collector-api**: FastAPI backend service
- **web-console**: React frontend application

## Quick Start

### Start all services

```bash
cd infra/docker
docker-compose up
```

Or in detached mode:
```bash
docker-compose up -d
```

### Access the services

- **Web Console**: http://localhost:3001
- **API Docs**: http://localhost:8000/docs
- **PostgreSQL**: localhost:5432

### Stop all services

```bash
docker-compose down
```

To also remove volumes (database data):
```bash
docker-compose down -v
```

## Development Workflow

### View logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f collector-api
docker-compose logs -f web-console
docker-compose logs -f postgres
```

### Rebuild services

After code changes:
```bash
# Rebuild specific service
docker-compose up -d --build collector-api

# Rebuild all
docker-compose up -d --build
```

### Run database migrations

```bash
docker-compose exec collector-api alembic upgrade head
```

### Access PostgreSQL

```bash
docker-compose exec postgres psql -U llmops -d llmops_farsi
```

Example queries:
```sql
-- Check table structure
\dt

-- Count logs
SELECT COUNT(*) FROM llm_logs;

-- View recent logs
SELECT id, app_name, model_name, status, latency_ms, timestamp_utc
FROM llm_logs
ORDER BY timestamp_utc DESC
LIMIT 10;
```

## Sending Test Logs

### Using curl

```bash
curl -X POST http://localhost:8000/v1/logs \
  -H "X-API-Key: dev-key-12345" \
  -H "Content-Type: application/json" \
  -d '{
    "logs": [
      {
        "app_name": "test-app",
        "environment": "dev",
        "model_name": "gpt-4-turbo",
        "provider_name": "openai",
        "latency_ms": 1500,
        "status": "success",
        "input_tokens": 100,
        "output_tokens": 200,
        "estimated_cost_usd": 0.001,
        "request_content_preview": "Test question",
        "response_content_preview": "Test response",
        "tags": ["test"]
      }
    ]
  }'
```

### Using Python client

```bash
# From project root
cd clients/python-logger
pip install -e .

python examples/openai_example.py
```

## Seed Data

To add sample logs for testing:

```bash
docker-compose exec collector-api python -c "
from src.core.database import SessionLocal
from src.models.llm_log import LLMLog
from datetime import datetime

db = SessionLocal()

# Create sample logs
for i in range(10):
    log = LLMLog(
        app_name='sample-app',
        environment='dev',
        model_name='gpt-3.5-turbo',
        provider_name='openai',
        latency_ms=500 + i * 100,
        status='success',
        input_tokens=100,
        output_tokens=200,
        estimated_cost_usd=0.0001
    )
    db.add(log)

db.commit()
print('Created 10 sample logs')
"
```

## Troubleshooting

### Port already in use

If ports 5432, 8000, or 3001 are already in use, edit `docker-compose.yml` to use different ports:

```yaml
ports:
  - "15432:5432"  # PostgreSQL
  - "18000:8000"  # API
  - "13001:3001"  # Web Console
```

### Database connection errors

Check if PostgreSQL is healthy:
```bash
docker-compose ps
docker-compose logs postgres
```

### Web Console cannot connect to API

1. Ensure collector-api is running: `docker-compose ps`
2. Check API health: `curl http://localhost:8000/health`
3. Verify CORS settings in `.env`

### Hot reload not working

For development with hot reload, use volumes:
```yaml
volumes:
  - ../../apps/collector-api:/app
  - ../../apps/web-console:/app
```

These are already configured in the docker-compose.yml.

## Production Deployment

For production, create optimized builds:

```bash
# Build production images
docker-compose -f docker-compose.prod.yml build

# Run in production mode
docker-compose -f docker-compose.prod.yml up -d
```

See `docker-compose.prod.yml` for production configuration.
