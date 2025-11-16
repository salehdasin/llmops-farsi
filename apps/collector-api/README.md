# LLMOps Farsi - Collector API

FastAPI-based service for ingesting and analyzing LLM interaction logs.

## Features

- **Log Ingestion**: Batch endpoint for storing LLM logs
- **Log Querying**: Filtered, paginated access to logs
- **Metrics & Analytics**: Pre-built aggregations for costs, latency, and usage
- **API Key Authentication**: Simple but secure access control
- **PostgreSQL Storage**: Reliable persistence with proper indexing

## Quick Start

### Installation

```bash
cd apps/collector-api

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

Edit `.env`:
```env
DATABASE_URL=postgresql://llmops:llmops@localhost:5432/llmops_farsi
API_KEYS=your-secret-key-here
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
```

### Run Database

Using Docker:
```bash
docker run -d \
  --name llmops-postgres \
  -e POSTGRES_USER=llmops \
  -e POSTGRES_PASSWORD=llmops \
  -e POSTGRES_DB=llmops_farsi \
  -p 5432:5432 \
  postgres:16-alpine
```

### Run API

```bash
python -m src.main
```

Or with uvicorn directly:
```bash
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

API will be available at:
- **Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health**: http://localhost:8000/health

## API Endpoints

### POST /v1/logs

Create one or more log entries.

**Request**:
```json
{
  "logs": [
    {
      "app_name": "resume-bot",
      "environment": "production",
      "model_name": "gpt-4-turbo",
      "provider_name": "openai",
      "latency_ms": 1450,
      "status": "success",
      "input_tokens": 320,
      "output_tokens": 850,
      "estimated_cost_usd": 0.00234,
      "request_content_preview": "لطفاً رزومه من را بررسی کنید...",
      "response_content_preview": "رزومه شما نقاط قوت خوبی دارد...",
      "tags": ["fa", "resume-review"]
    }
  ]
}
```

**Response**:
```json
{
  "created": 1,
  "ids": ["550e8400-e29b-41d4-a716-446655440000"],
  "message": "Successfully created 1 log entries"
}
```

### GET /v1/logs

List logs with filtering and pagination.

**Query Parameters**:
- `app_name`: Filter by application
- `environment`: Filter by environment (dev/staging/production)
- `status`: Filter by status
- `provider_name`: Filter by provider
- `tag`: Filter by tag
- `date_from`: Start date (UTC)
- `date_to`: End date (UTC)
- `page`: Page number (default: 1)
- `page_size`: Items per page (default: 50, max: 500)

**Example**:
```bash
curl -H "X-API-Key: your-key" \
  "http://localhost:8000/v1/logs?app_name=resume-bot&page=1&page_size=20"
```

### GET /v1/logs/{log_id}

Get a specific log by ID.

### GET /v1/metrics/overview

Get aggregated metrics for a time period.

**Query Parameters**:
- `date_from`: Start date (default: 24h ago)
- `date_to`: End date (default: now)
- `app_name`: Filter by app
- `environment`: Filter by environment

**Response**:
```json
{
  "total_requests": 1247,
  "success_count": 1175,
  "error_count": 72,
  "success_rate": 94.2,
  "avg_latency_ms": 1450.5,
  "p95_latency_ms": 3200.0,
  "total_cost_usd": 12.34,
  "total_input_tokens": 398000,
  "total_output_tokens": 1059000,
  "by_provider": [...],
  "by_model": [...]
}
```

### GET /v1/metrics/apps

Get per-application metrics.

**Query Parameters**:
- `date_from`: Start date (default: 7 days ago)
- `date_to`: End date (default: now)
- `environment`: Filter by environment

## Authentication

All endpoints (except `/` and `/health`) require an API key via the `X-API-Key` header:

```bash
curl -H "X-API-Key: your-secret-key" http://localhost:8000/v1/logs
```

## Development

### Run tests

```bash
pip install -e ".[dev]"
pytest
```

### Code formatting

```bash
black src/
ruff check src/
```

### Type checking

```bash
mypy src/
```

## Database Schema

See [/docs/log-schema.md](../../docs/log-schema.md) for the complete schema specification.

## Docker Deployment

See [/infra/docker](../../infra/docker) for Docker Compose setup.
