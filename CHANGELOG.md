# Changelog

All notable changes to the LLMOps Farsi project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-01-16

### Added

#### Core Documentation
- Created comprehensive vision document explaining project goals and non-goals
- Defined canonical LLM log schema with PostgreSQL implementation
- Added usage examples for three real-world Persian scenarios:
  - Resume review bot
  - Business intelligence assistant
  - Customer support chatbot

#### Collector API (FastAPI)
- Built REST API for log ingestion and analytics
- Implemented `POST /v1/logs` endpoint for batch log ingestion
- Implemented `GET /v1/logs` endpoint with filtering and pagination
- Implemented `GET /v1/metrics/overview` for aggregated metrics
- Implemented `GET /v1/metrics/apps` for per-application analytics
- Added API key authentication via `X-API-Key` header
- Configured CORS for web console integration
- Set up Alembic for database migrations

#### Database Schema
- Designed comprehensive PostgreSQL schema for LLM logs
- Created indexes for common query patterns (timestamp, app_name, status, tags)
- Added support for JSONB metadata and array tags
- Implemented proper constraints for enums and data validation

#### Python Client Library
- Built `llmops-farsi-logger` package with sync and async support
- Implemented automatic batching and background flushing
- Added retry logic with exponential backoff
- Created `@track_llm_call` decorator for automatic instrumentation
- Provided context manager support for clean resource management
- Included example for OpenAI integration

#### Node.js Client Library
- Built TypeScript client with full type definitions
- Implemented batching and retry logic
- Added Express middleware example
- Provided comprehensive API documentation

#### Web Console (React)
- Created minimal SPA with three main views:
  - Dashboard: Overview metrics with time range selection
  - Logs: Paginated table with filtering capabilities
  - Apps: Per-application cost and performance analysis
- Built with Vite for fast development
- Implemented responsive design with clean UI
- Added support for Persian (RTL) text display

#### Infrastructure
- Created Docker Compose setup for local development
- Configured PostgreSQL, Collector API, and Web Console services
- Added health checks and dependency management
- Included volume mounting for hot reload during development
- Provided seed data scripts and troubleshooting guide

#### Testing
- Added API endpoint tests
- Created schema validation tests
- Configured pytest for Python tests

### Technical Details

**Monorepo Structure:**
```
/apps
  /collector-api      ← FastAPI service
  /web-console        ← React frontend
/clients
  /python-logger      ← Python SDK
  /node-logger        ← Node.js SDK
/infra
  /docker             ← Docker Compose setup
/docs                 ← Documentation
```

**Tech Stack:**
- **Backend**: Python 3.11, FastAPI, SQLAlchemy, PostgreSQL
- **Frontend**: React 18, TypeScript, Vite
- **Clients**: Python 3.9+, Node.js 20+
- **Infrastructure**: Docker, Docker Compose

**Database Indexes:**
- `idx_llm_logs_timestamp` - For time-based queries
- `idx_llm_logs_app_name` - For app filtering
- `idx_llm_logs_status` - For status filtering
- `idx_llm_logs_tags` - GIN index for tag searches
- `idx_llm_logs_meta` - GIN index for metadata queries

**API Performance:**
- Batch ingestion supports up to 1000 logs per request
- Pagination capped at 500 items per page
- Background log flushing every 5 seconds (configurable)

### Documentation

- README for each component (API, web console, clients)
- Docker deployment guide
- Usage examples for three Persian use cases
- Complete log schema specification
- API documentation via FastAPI Swagger UI

### Rationale

**Why PostgreSQL?**
- Excellent JSON support for flexible metadata
- Robust indexing for time-series data
- Mature ecosystem and tooling
- Easy to operate for small teams

**Why FastAPI?**
- Automatic OpenAPI documentation
- High performance async support
- Excellent type safety with Pydantic
- Easy to extend and customize

**Why Vite + React?**
- Fast development experience
- Minimal boilerplate
- TypeScript support out of the box
- Easy to deploy as static files

**Design Decisions:**
- **Privacy-first**: Content previews are truncated by default
- **Cost tracking**: Estimated costs calculated client-side for flexibility
- **Simple auth**: API keys for now, extensible to OAuth/RBAC later
- **No vendor lock-in**: All open source, self-hosted

### Known Limitations

- No real-time dashboard updates (requires manual refresh)
- No alerting or webhooks (planned for v2)
- API key rotation requires manual update
- No built-in PII detection (users must redact before sending)

### Next Steps

See `/docs/vision.md` for the roadmap.

---

## [Unreleased]

### Planned for v1.1
- Session-based conversation analysis
- Automatic PII detection and redaction
- Prometheus metrics export
- Grafana dashboard templates

### Planned for v2.0
- Prompt version tracking
- A/B testing support
- Advanced alerting (Slack, email webhooks)
- OpenTelemetry integration
