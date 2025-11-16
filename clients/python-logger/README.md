# LLMOps Farsi - Python Client Library

Python client library for logging LLM interactions to the LLMOps Farsi observability platform.

## Installation

```bash
# From source (for development)
cd clients/python-logger
pip install -e .

# Or install from PyPI (when published)
# pip install llmops-farsi-logger
```

## Quick Start

### Basic Usage

```python
from llmops_farsi import LLMLogger, Environment, LogStatus

# Initialize logger
logger = LLMLogger(
    api_url="http://localhost:8000",
    api_key="your-api-key",
    app_name="my-app",
    environment=Environment.PRODUCTION
)

# Log an LLM interaction
logger.log(
    model_name="gpt-4-turbo",
    provider_name="openai",
    latency_ms=1450,
    status=LogStatus.SUCCESS,
    input_tokens=320,
    output_tokens=850,
    estimated_cost_usd=0.00234,
    request_content_preview="What is the capital of France?",
    response_content_preview="The capital of France is Paris.",
    tags=["question-answering", "geography"]
)

# Flush logs (send immediately)
logger.flush()

# Close logger (flushes remaining logs)
logger.close()
```

### Context Manager

```python
with LLMLogger(
    api_url="http://localhost:8000",
    api_key="your-api-key",
    app_name="my-app"
) as logger:
    logger.log(
        model_name="gpt-3.5-turbo",
        provider_name="openai",
        latency_ms=500,
        status=LogStatus.SUCCESS
    )
    # Automatically flushes and closes on exit
```

### Async Usage

```python
import asyncio
from llmops_farsi import LLMLogger, Environment, LogStatus

async def main():
    async with LLMLogger(
        api_url="http://localhost:8000",
        api_key="your-api-key",
        app_name="my-async-app",
        environment=Environment.PRODUCTION
    ) as logger:
        await logger.log_async(
            model_name="claude-3-opus",
            provider_name="anthropic",
            latency_ms=2100,
            status=LogStatus.SUCCESS,
            input_tokens=450,
            output_tokens=1200
        )

asyncio.run(main())
```

### Decorator for Automatic Tracking

```python
from llmops_farsi import LLMLogger, track_llm_call
import openai
import time

logger = LLMLogger(
    api_url="http://localhost:8000",
    api_key="your-api-key",
    app_name="resume-bot"
)

@track_llm_call(
    logger,
    model_name="gpt-4-turbo",
    provider_name="openai"
)
async def review_resume(resume_text: str) -> dict:
    """Call OpenAI to review a resume"""
    response = await openai.ChatCompletion.acreate(
        model="gpt-4-turbo",
        messages=[
            {"role": "system", "content": "You are a resume reviewer."},
            {"role": "user", "content": f"Review this resume:\n{resume_text}"}
        ]
    )

    return {
        "response": response.choices[0].message.content,
        "input_tokens": response.usage.prompt_tokens,
        "output_tokens": response.usage.completion_tokens,
        "request_content_preview": resume_text[:500],
        "response_content_preview": response.choices[0].message.content[:1000]
    }

# Usage - logging happens automatically
result = await review_resume("My resume text...")
```

## Configuration

### Environment Variables

Create a `.env` file or set environment variables:

```env
LLMOPS_API_URL=http://localhost:8000
LLMOPS_API_KEY=your-api-key
LLMOPS_APP_NAME=my-app
LLMOPS_ENVIRONMENT=production
```

Load with:
```python
from dotenv import load_dotenv
import os

load_dotenv()

logger = LLMLogger(
    api_url=os.getenv("LLMOPS_API_URL"),
    api_key=os.getenv("LLMOPS_API_KEY"),
    app_name=os.getenv("LLMOPS_APP_NAME"),
    environment=os.getenv("LLMOPS_ENVIRONMENT", "dev")
)
```

### Batching and Performance

```python
logger = LLMLogger(
    api_url="http://localhost:8000",
    api_key="your-api-key",
    app_name="my-app",
    batch_size=50,  # Send after 50 logs
    flush_interval=10.0,  # Or every 10 seconds
    max_retries=3,  # Retry failed sends
    timeout=5.0,  # HTTP timeout
    auto_flush=True  # Background flushing
)
```

## Examples

See the [examples/](./examples/) directory for complete examples:

- `openai_example.py` - Logging OpenAI calls
- `anthropic_example.py` - Logging Anthropic (Claude) calls
- `ollama_example.py` - Logging local Ollama models
- `langchain_example.py` - Integration with LangChain

## API Reference

### LLMLogger

Main logger class for logging LLM interactions.

**Constructor Parameters:**
- `api_url` (str): Base URL of the collector API
- `api_key` (str): API key for authentication
- `app_name` (str): Name of your application
- `environment` (Environment | str): Deployment environment
- `app_version` (str, optional): Version of your application
- `batch_size` (int): Number of logs to batch before sending (default: 10)
- `flush_interval` (float): Seconds between automatic flushes (default: 5.0)
- `max_retries` (int): Maximum retry attempts (default: 3)
- `timeout` (float): HTTP timeout in seconds (default: 10.0)
- `auto_flush` (bool): Enable background flushing (default: True)

**Methods:**
- `log(**kwargs)`: Log an interaction (sync)
- `log_async(**kwargs)`: Log an interaction (async)
- `flush()`: Send all queued logs immediately (sync)
- `flush_async()`: Send all queued logs immediately (async)
- `close()`: Close logger and flush (sync)
- `close_async()`: Close logger and flush (async)

### LogEntry

See [full schema documentation](../../docs/log-schema.md) for all available fields.

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black src/
ruff check src/

# Type checking
mypy src/
```

## License

MIT License - see LICENSE file for details.
