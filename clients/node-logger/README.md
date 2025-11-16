# LLMOps Farsi - Node.js Client Library

TypeScript/Node.js client library for logging LLM interactions to the LLMOps Farsi observability platform.

## Installation

```bash
# From source (for development)
cd clients/node-logger
npm install
npm run build

# Or install from npm (when published)
# npm install @llmops-farsi/node-logger
```

## Quick Start

### Basic Usage (TypeScript)

```typescript
import { LLMLogger, Environment, LogStatus } from '@llmops-farsi/node-logger';

// Initialize logger
const logger = new LLMLogger({
  api_url: 'http://localhost:8000',
  api_key: 'your-api-key',
  app_name: 'my-node-app',
  environment: Environment.PRODUCTION,
});

// Log an LLM interaction
logger.log({
  model_name: 'gpt-4-turbo',
  provider_name: 'openai',
  latency_ms: 1450,
  status: LogStatus.SUCCESS,
  input_tokens: 320,
  output_tokens: 850,
  estimated_cost_usd: 0.00234,
  request_content_preview: 'What is the capital of France?',
  response_content_preview: 'The capital of France is Paris.',
  tags: ['question-answering', 'geography'],
});

// Flush logs immediately
await logger.flush();

// Close logger (flushes remaining logs)
await logger.close();
```

### Express Middleware

```typescript
import express from 'express';
import { LLMLogger, Environment, LogStatus } from '@llmops-farsi/node-logger';

const app = express();
const logger = new LLMLogger({
  api_url: process.env.LLMOPS_API_URL || 'http://localhost:8000',
  api_key: process.env.LLMOPS_API_KEY!,
  app_name: 'bi-assistant',
  environment: Environment.PRODUCTION,
});

app.post('/api/chat', async (req, res) => {
  const { message, userId, sessionId } = req.body;
  const startTime = Date.now();

  try {
    // Call your LLM API
    const response = await callAI(message);
    const latencyMs = Date.now() - startTime;

    // Log the interaction
    logger.log({
      user_id: `hash:${hashUserId(userId)}`,
      session_id: sessionId,
      request_content_preview: message.substring(0, 500),
      response_content_preview: response.text.substring(0, 1000),
      model_name: 'claude-3-opus',
      provider_name: 'anthropic',
      latency_ms: latencyMs,
      input_tokens: response.usage.input_tokens,
      output_tokens: response.usage.output_tokens,
      estimated_cost_usd: calculateCost(response.usage),
      status: LogStatus.SUCCESS,
      tags: ['fa', 'bi-query'],
    });

    res.json({ response: response.text });
  } catch (error: any) {
    const latencyMs = Date.now() - startTime;

    // Log error
    logger.log({
      user_id: `hash:${hashUserId(userId)}`,
      session_id: sessionId,
      request_content_preview: message.substring(0, 500),
      model_name: 'claude-3-opus',
      provider_name: 'anthropic',
      latency_ms: latencyMs,
      status: LogStatus.ERROR,
      error_type: error.constructor.name,
      error_message: error.message,
      tags: ['fa', 'bi-query', 'error'],
    });

    res.status(500).json({ error: 'Failed to process request' });
  }
});

// Graceful shutdown
process.on('SIGINT', async () => {
  console.log('Shutting down...');
  await logger.close();
  process.exit(0);
});

app.listen(3000, () => {
  console.log('Server running on port 3000');
});
```

### JavaScript (CommonJS)

```javascript
const { LLMLogger, Environment, LogStatus } = require('@llmops-farsi/node-logger');

const logger = new LLMLogger({
  api_url: 'http://localhost:8000',
  api_key: 'your-api-key',
  app_name: 'my-app',
  environment: 'production',
});

logger.log({
  model_name: 'gpt-3.5-turbo',
  provider_name: 'openai',
  latency_ms: 500,
  status: 'success',
});

// Don't forget to close
logger.close();
```

## Configuration

### Environment Variables

```bash
LLMOPS_API_URL=http://localhost:8000
LLMOPS_API_KEY=your-api-key
LLMOPS_APP_NAME=my-app
LLMOPS_ENVIRONMENT=production
```

Load with:
```typescript
import dotenv from 'dotenv';
dotenv.config();

const logger = new LLMLogger({
  api_url: process.env.LLMOPS_API_URL!,
  api_key: process.env.LLMOPS_API_KEY!,
  app_name: process.env.LLMOPS_APP_NAME!,
  environment: process.env.LLMOPS_ENVIRONMENT as Environment,
});
```

### Advanced Options

```typescript
const logger = new LLMLogger({
  api_url: 'http://localhost:8000',
  api_key: 'your-api-key',
  app_name: 'my-app',
  environment: Environment.PRODUCTION,
  batch_size: 50, // Send after 50 logs
  flush_interval: 10, // Or every 10 seconds
  max_retries: 3, // Retry failed sends
  timeout: 5, // HTTP timeout in seconds
});
```

## Examples

See the [examples/](./examples/) directory for complete examples:

- `express-example.ts` - Express.js integration
- `openai-example.ts` - Logging OpenAI calls
- `anthropic-example.ts` - Logging Anthropic calls

## API Reference

### LLMLogger

**Constructor Options:**
- `api_url` (string): Base URL of the collector API
- `api_key` (string): API key for authentication
- `app_name` (string): Name of your application
- `environment` (Environment | string): Deployment environment
- `app_version` (string, optional): Version of your application
- `batch_size` (number): Logs to batch before sending (default: 10)
- `flush_interval` (number): Seconds between auto-flushes (default: 5)
- `max_retries` (number): Maximum retry attempts (default: 3)
- `timeout` (number): HTTP timeout in seconds (default: 10)

**Methods:**
- `log(entry: Partial<LogEntry>)`: Log an interaction
- `flush(): Promise<boolean>`: Send all queued logs immediately
- `close(): Promise<void>`: Close logger and flush

### Types

See [full schema documentation](../../docs/log-schema.md) for all available fields.

## Development

```bash
# Install dependencies
npm install

# Build
npm run build

# Watch mode
npm run dev

# Lint
npm run lint

# Format
npm run format

# Test
npm test
```

## License

MIT License - see LICENSE file for details.
