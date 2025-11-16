# LLMOps Farsi 🚀

<div align="center">

**A lightweight, self-hosted observability stack for LLM-based applications**

*Optimized for Persian workflows • Privacy-first • Easy to extend*

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Node 20+](https://img.shields.io/badge/node-20+-green.svg)](https://nodejs.org/)

[Features](#features) • [Quick Start](#quick-start) • [Documentation](#documentation) • [Examples](#examples) • [Contributing](#contributing)

</div>

---

## What is LLMOps Farsi?

LLMOps Farsi helps you **monitor, debug, and optimize** your LLM-powered applications by providing:

- 📊 **Unified logging** across OpenAI, Anthropic, Azure, and local models
- 💰 **Cost tracking** with per-request and aggregate estimates
- ⚡ **Performance metrics** (latency, tokens, error rates)
- 🔍 **Searchable logs** with Persian text support
- 📈 **Analytics dashboard** for visualizing trends
- 🐳 **Docker-ready** for easy self-hosting

Perfect for Persian-language chatbots, AI assistants, and any application using LLMs in production.

## Features

### 🎯 Canonical Log Schema
A standard format for LLM interactions that captures:
- Request/response content (with privacy controls)
- Token usage and cost estimates
- Latency and performance metrics
- Error tracking with full context
- Persian-specific metadata

### 🔌 Language-Agnostic Clients
Easy-to-integrate libraries:
- **Python** (async/sync, decorators, context managers)
- **Node.js** (TypeScript, Express middleware)

### 🗄️ Self-Hosted Backend
- **FastAPI** collector API with batch ingestion
- **PostgreSQL** storage with proper indexing
- **Analytics endpoints** for common queries
- **API key authentication**

### 🖥️ Web Console
A minimal React interface to:
- Browse recent LLM interactions
- Filter by app, user, status, or tags
- View cost and performance trends
- Debug failures with full error context

## Quick Start

### Prerequisites
- Docker & Docker Compose
- OR: Python 3.11+, Node 20+, PostgreSQL 16

### Run with Docker (Recommended)

```bash
# Clone the repository
git clone https://github.com/your-org/llmops-farsi.git
cd llmops-farsi

# Start all services
cd infra/docker
docker-compose up

# Access the web console
open http://localhost:3001

# API docs
open http://localhost:8000/docs
```

That's it! 🎉

### Manual Setup

<details>
<summary>Click to expand manual setup instructions</summary>

#### 1. Start PostgreSQL

```bash
docker run -d \
  --name llmops-postgres \
  -e POSTGRES_USER=llmops \
  -e POSTGRES_PASSWORD=llmops \
  -e POSTGRES_DB=llmops_farsi \
  -p 5432:5432 \
  postgres:16-alpine
```

#### 2. Run Collector API

```bash
cd apps/collector-api

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with your settings

# Run migrations
alembic upgrade head

# Start server
python -m src.main
```

#### 3. Run Web Console

```bash
cd apps/web-console

# Install dependencies
npm install

# Configure
cp .env.example .env
# Edit .env with your settings

# Start dev server
npm run dev
```

#### 4. Install Python Client

```bash
cd clients/python-logger
pip install -e .
```

</details>

## Usage Examples

### Python Client

```python
from llmops_farsi import LLMLogger, Environment, LogStatus
import openai

# Initialize logger
logger = LLMLogger(
    api_url="http://localhost:8000",
    api_key="dev-key-12345",
    app_name="resume-bot",
    environment=Environment.PRODUCTION
)

# Call your LLM
response = openai.ChatCompletion.create(
    model="gpt-4-turbo",
    messages=[{"role": "user", "content": "رزومه من را بررسی کن"}]
)

# Log the interaction
logger.log(
    model_name="gpt-4-turbo",
    provider_name="openai",
    latency_ms=1450,
    status=LogStatus.SUCCESS,
    input_tokens=response.usage.prompt_tokens,
    output_tokens=response.usage.completion_tokens,
    estimated_cost_usd=0.00234,
    request_content_preview="رزومه من را بررسی کن",
    response_content_preview=response.choices[0].message.content[:500],
    tags=["fa", "resume-review"]
)

# Flush and close
logger.close()
```

### Node.js Client

```typescript
import { LLMLogger, Environment, LogStatus } from '@llmops-farsi/node-logger';
import Anthropic from '@anthropic-ai/sdk';

const logger = new LLMLogger({
  api_url: 'http://localhost:8000',
  api_key: 'dev-key-12345',
  app_name: 'bi-assistant',
  environment: Environment.PRODUCTION,
});

// Call Claude
const response = await anthropic.messages.create({
  model: 'claude-3-opus-20240229',
  messages: [{ role: 'user', content: 'فروش ماه گذشته چقدر بود؟' }],
});

// Log automatically
logger.log({
  model_name: 'claude-3-opus-20240229',
  provider_name: 'anthropic',
  latency_ms: 2100,
  status: LogStatus.SUCCESS,
  input_tokens: response.usage.input_tokens,
  output_tokens: response.usage.output_tokens,
  tags: ['fa', 'bi-query'],
});

await logger.close();
```

## Project Structure

```
llmops-farsi/
├── apps/
│   ├── collector-api/      # FastAPI backend
│   │   ├── src/            # Source code
│   │   ├── tests/          # API tests
│   │   └── alembic/        # Database migrations
│   └── web-console/        # React frontend
│       └── src/
│           ├── pages/      # Dashboard, Logs, Apps views
│           └── services/   # API client
├── clients/
│   ├── python-logger/      # Python SDK
│   │   ├── src/llmops_farsi/
│   │   └── examples/       # Usage examples
│   └── node-logger/        # Node.js SDK
│       └── src/
├── infra/
│   └── docker/             # Docker Compose setup
└── docs/
    ├── vision.md           # Project philosophy
    ├── log-schema.md       # Schema specification
    └── usage-examples.md   # Real-world scenarios
```

## Documentation

- **[Vision & Philosophy](docs/vision.md)** - What problems this solves (and doesn't)
- **[Log Schema](docs/log-schema.md)** - Complete schema specification
- **[Usage Examples](docs/usage-examples.md)** - Persian chatbot scenarios
- **[API Reference](apps/collector-api/README.md)** - Collector API docs
- **[Python Client](clients/python-logger/README.md)** - Python SDK guide
- **[Node.js Client](clients/node-logger/README.md)** - TypeScript SDK guide
- **[Docker Guide](infra/docker/README.md)** - Deployment instructions

## Real-World Examples

See [docs/usage-examples.md](docs/usage-examples.md) for detailed examples:

1. **Resume Review Bot** - Persian resume feedback with PII redaction
2. **BI Assistant** - Answering sales questions from dashboards
3. **Customer Support** - E-commerce chatbot with cost optimization

## API Endpoints

### `POST /v1/logs`
Batch ingest LLM logs (up to 1000 per request)

### `GET /v1/logs`
Query logs with filters:
- `app_name`, `environment`, `status`
- `date_from`, `date_to`
- `tag`, `provider_name`
- Pagination support

### `GET /v1/metrics/overview`
Aggregated metrics:
- Total requests, success/error rate
- Avg and p95 latency
- Total cost and tokens
- Breakdown by provider and model

### `GET /v1/metrics/apps`
Per-application metrics for cost analysis

Full API docs: http://localhost:8000/docs

## Tech Stack

| Component | Technology |
|-----------|-----------|
| **Backend** | Python 3.11, FastAPI, SQLAlchemy |
| **Database** | PostgreSQL 16 with JSONB |
| **Frontend** | React 18, TypeScript, Vite |
| **Clients** | Python 3.9+, Node.js 20+ |
| **Deployment** | Docker, Docker Compose |

## Development

### Run tests

```bash
# API tests
cd apps/collector-api
pytest

# Client tests
cd clients/python-logger
pytest
```

### Code quality

```bash
# Python
black apps/collector-api/src
ruff check apps/collector-api/src
mypy apps/collector-api/src

# TypeScript
cd apps/web-console
npm run lint
npm run format
```

## What's Next?

See our [CHANGELOG](CHANGELOG.md) for recent updates and [docs/vision.md](docs/vision.md) for the roadmap.

**Planned features:**
- Session-based conversation analysis
- Automatic PII detection
- Prometheus/Grafana integration
- Prompt version tracking
- A/B testing support

## Contributing

We welcome contributions! Areas where you can help:

- 🌍 **Client libraries** for other languages (Go, Rust, .NET)
- 🔌 **Integrations** with LangChain, LlamaIndex, Haystack
- 📊 **Dashboard templates** for Grafana
- 🧪 **More tests** and examples
- 📖 **Persian translations** of docs

## Philosophy

**LLMOps Farsi** is designed to be:

1. **Simple over Sophisticated** - Boring technology that works
2. **Privacy by Default** - Content truncation, PII redaction
3. **Cost Transparent** - Track spending to optimize budgets
4. **Persian-First** - RTL support, Persian examples
5. **Composable** - Use with any LLM library or framework

See [docs/vision.md](docs/vision.md) for our full philosophy.

## License

MIT License - see [LICENSE](LICENSE) for details.

## Acknowledgments

Built for Persian-language startups, researchers, and developers who need simple, self-hosted LLM observability.

---

<div align="center">

**[⭐ Star this repo](https://github.com/your-org/llmops-farsi)** if you find it useful!

Made with ❤️ for the Persian AI community

</div>
