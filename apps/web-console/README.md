# LLMOps Farsi - Web Console

React-based web interface for exploring LLM logs and metrics.

## Features

- **Dashboard**: Overview of requests, success rate, latency, and cost metrics
- **Logs View**: Browse and filter LLM interaction logs
- **Apps View**: Per-application metrics and cost analysis

## Quick Start

### Installation

```bash
cd apps/web-console
npm install
```

### Configuration

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Edit `.env`:
```env
VITE_API_URL=http://localhost:8000
VITE_API_KEY=your-api-key
```

### Development

```bash
npm run dev
```

Open http://localhost:3001

### Production Build

```bash
npm run build
npm run preview
```

## Views

### Dashboard
- Total requests, success rate, latency, and cost
- Breakdown by provider and model
- Time range selection (1h, 24h, 7d, 30d)

### Logs
- Paginated list of LLM interactions
- Filters: app name, environment, status, provider, tag
- Preview of request/response content
- Error messages for failed requests

### Apps
- Per-application metrics
- Request count, error rate, latency
- Token usage and cost breakdown

## Development

### Build

```bash
npm run build
```

### Lint

```bash
npm run lint
```

### Format

```bash
npm run format
```

## Docker Deployment

See [/infra/docker](../../infra/docker) for Docker setup.
