# LLM Log Schema Specification

## Overview

Every LLM interaction logged through **llmops-farsi** follows a canonical schema designed to capture:
- **What happened**: request/response content
- **How it performed**: latency, tokens, cost
- **Context**: user, session, application
- **Outcome**: success, error, timeout

This schema balances **completeness** (capturing enough to debug) with **privacy** (not storing excessive PII) and **efficiency** (queryable at scale).

## Schema Fields

### Core Identity

| Field | Type | Required | Description | Example |
|-------|------|----------|-------------|---------|
| `id` | UUID | Yes | Unique identifier for this log entry | `550e8400-e29b-41d4-a716-446655440000` |
| `timestamp_utc` | ISO 8601 DateTime | Yes | When the request was made (UTC) | `2025-01-15T10:30:45.123Z` |

### Application Context

| Field | Type | Required | Description | Example |
|-------|------|----------|-------------|---------|
| `app_name` | String (max 100) | Yes | Name of the application making the request | `resume-bot`, `bi-assistant` |
| `environment` | Enum | Yes | Deployment environment | `dev`, `staging`, `production` |
| `app_version` | String (max 50) | No | Version of the application | `v1.2.3`, `2025-01-15` |

### User & Session

| Field | Type | Required | Description | Example |
|-------|------|----------|-------------|---------|
| `user_id` | String (max 255) | No | Hashed or pseudonymous user identifier | `hash:a3f5d9...`, `user_12345` |
| `session_id` | String (max 255) | No | Conversation or request session ID | `sess_abc123` |
| `request_id` | String (max 255) | No | External request ID for correlation | `req_xyz789` |

### Request Details

| Field | Type | Required | Description | Example |
|-------|------|----------|-------------|---------|
| `request_role` | Enum | No | Role of the message sender | `user`, `system`, `assistant`, `tool`, `function` |
| `request_content_preview` | Text | No | Truncated request content (first N chars) | `کاربر پرسید: رزومه من چطور است؟...` |
| `request_full_content` | Text | No | Full request (optional, for debugging) | Full prompt text |
| `request_content_length` | Integer | No | Character count of original request | `1250` |
| `request_language` | String (max 10) | No | Detected language code | `fa`, `en`, `fa-en` (mixed) |

### Response Details

| Field | Type | Required | Description | Example |
|-------|------|----------|-------------|---------|
| `response_content_preview` | Text | No | Truncated response (first N chars) | `رزومه شما نیاز به بهبود در بخش...` |
| `response_full_content` | Text | No | Full response (optional) | Full model output |
| `response_content_length` | Integer | No | Character count of response | `3420` |

### Token Usage

| Field | Type | Required | Description | Example |
|-------|------|----------|-------------|---------|
| `input_tokens` | Integer | No | Number of tokens in the request | `320` |
| `output_tokens` | Integer | No | Number of tokens in the response | `850` |
| `total_tokens` | Integer | No | Sum of input + output tokens | `1170` |

### Model Information

| Field | Type | Required | Description | Example |
|-------|------|----------|-------------|---------|
| `model_name` | String (max 100) | Yes | Name/ID of the LLM used | `gpt-4-turbo`, `claude-3-opus`, `llama-3-70b` |
| `provider_name` | String (max 100) | Yes | LLM provider | `openai`, `anthropic`, `azure`, `ollama` |
| `model_version` | String (max 50) | No | Specific model version | `2024-01-25`, `v3.5` |
| `temperature` | Float | No | Sampling temperature used | `0.7` |
| `max_tokens` | Integer | No | Maximum tokens requested | `2000` |

### Performance Metrics

| Field | Type | Required | Description | Example |
|-------|------|----------|-------------|---------|
| `latency_ms` | Integer | Yes | Total request duration in milliseconds | `1450` |
| `time_to_first_token_ms` | Integer | No | Time until first token (streaming) | `320` |
| `estimated_cost_usd` | Decimal(10,6) | No | Estimated cost in USD | `0.002340` |

### Status & Errors

| Field | Type | Required | Description | Example |
|-------|------|----------|-------------|---------|
| `status` | Enum | Yes | Outcome of the request | `success`, `error`, `timeout`, `cancelled`, `rate_limited` |
| `error_type` | String (max 100) | No | Category of error | `APIError`, `ValidationError`, `NetworkError` |
| `error_message` | Text | No | Detailed error message | `Rate limit exceeded: 10000 tokens/min` |
| `http_status_code` | Integer | No | HTTP status if applicable | `429`, `500` |

### Metadata

| Field | Type | Required | Description | Example |
|-------|------|----------|-------------|---------|
| `tags` | Array[String] | No | Custom tags for filtering/grouping | `["fa", "resume", "free-tier"]` |
| `meta` | JSONB | No | Application-specific metadata | `{"user_tier": "premium", "retry_count": 2}` |

## PostgreSQL Schema

```sql
CREATE TABLE llm_logs (
    -- Core Identity
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    timestamp_utc TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),

    -- Application Context
    app_name VARCHAR(100) NOT NULL,
    environment VARCHAR(20) NOT NULL CHECK (environment IN ('dev', 'staging', 'production')),
    app_version VARCHAR(50),

    -- User & Session
    user_id VARCHAR(255),
    session_id VARCHAR(255),
    request_id VARCHAR(255),

    -- Request Details
    request_role VARCHAR(20) CHECK (request_role IN ('user', 'system', 'assistant', 'tool', 'function')),
    request_content_preview TEXT,
    request_full_content TEXT,
    request_content_length INTEGER,
    request_language VARCHAR(10),

    -- Response Details
    response_content_preview TEXT,
    response_full_content TEXT,
    response_content_length INTEGER,

    -- Token Usage
    input_tokens INTEGER,
    output_tokens INTEGER,
    total_tokens INTEGER GENERATED ALWAYS AS (COALESCE(input_tokens, 0) + COALESCE(output_tokens, 0)) STORED,

    -- Model Information
    model_name VARCHAR(100) NOT NULL,
    provider_name VARCHAR(100) NOT NULL,
    model_version VARCHAR(50),
    temperature REAL,
    max_tokens INTEGER,

    -- Performance Metrics
    latency_ms INTEGER NOT NULL,
    time_to_first_token_ms INTEGER,
    estimated_cost_usd DECIMAL(10, 6),

    -- Status & Errors
    status VARCHAR(20) NOT NULL CHECK (status IN ('success', 'error', 'timeout', 'cancelled', 'rate_limited')),
    error_type VARCHAR(100),
    error_message TEXT,
    http_status_code INTEGER,

    -- Metadata
    tags TEXT[],
    meta JSONB
);

-- Indexes for common query patterns
CREATE INDEX idx_llm_logs_timestamp ON llm_logs(timestamp_utc DESC);
CREATE INDEX idx_llm_logs_app_name ON llm_logs(app_name);
CREATE INDEX idx_llm_logs_user_id ON llm_logs(user_id) WHERE user_id IS NOT NULL;
CREATE INDEX idx_llm_logs_session_id ON llm_logs(session_id) WHERE session_id IS NOT NULL;
CREATE INDEX idx_llm_logs_status ON llm_logs(status);
CREATE INDEX idx_llm_logs_provider ON llm_logs(provider_name);
CREATE INDEX idx_llm_logs_tags ON llm_logs USING GIN(tags);
CREATE INDEX idx_llm_logs_meta ON llm_logs USING GIN(meta);
CREATE INDEX idx_llm_logs_app_timestamp ON llm_logs(app_name, timestamp_utc DESC);
```

## Privacy Considerations

### Content Truncation
By default, clients should truncate content previews:
- **request_content_preview**: first 500 characters
- **response_content_preview**: first 1000 characters

This provides enough context for debugging while minimizing PII exposure.

### Full Content Storage
The `request_full_content` and `response_full_content` fields are **optional**.

**When to store full content:**
- Development/staging environments
- Explicit debugging sessions
- Applications with no PII concerns

**When to omit:**
- Production environments with user data
- Healthcare, financial, or HR applications
- GDPR/compliance-sensitive contexts

### PII Redaction
Applications should consider redacting PII before logging:
```python
# Example: redact emails and phone numbers
import re

def redact_pii(text: str) -> str:
    text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL]', text)
    text = re.sub(r'\b\d{10,11}\b', '[PHONE]', text)
    return text
```

### User ID Hashing
Never log raw user IDs. Always hash them:
```python
import hashlib

def hash_user_id(raw_user_id: str, salt: str) -> str:
    return f"hash:{hashlib.sha256(f'{raw_user_id}{salt}'.encode()).hexdigest()[:16]}"
```

## Example Log Entry

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "timestamp_utc": "2025-01-15T10:30:45.123Z",
  "app_name": "resume-bot",
  "environment": "production",
  "app_version": "v2.1.0",
  "user_id": "hash:a3f5d92c1b8e4f6a",
  "session_id": "sess_abc123xyz",
  "request_role": "user",
  "request_content_preview": "لطفاً رزومه من را بررسی کنید. من در زمینه توسعه نرم‌افزار 5 سال تجربه دارم...",
  "request_content_length": 1250,
  "request_language": "fa",
  "response_content_preview": "رزومه شما نقاط قوت خوبی دارد، اما پیشنهاد می‌کنم در بخش مهارت‌های فنی جزئیات بیشتری...",
  "response_content_length": 3420,
  "input_tokens": 320,
  "output_tokens": 850,
  "total_tokens": 1170,
  "model_name": "gpt-4-turbo",
  "provider_name": "openai",
  "temperature": 0.7,
  "max_tokens": 2000,
  "latency_ms": 1450,
  "time_to_first_token_ms": 320,
  "estimated_cost_usd": 0.00234,
  "status": "success",
  "tags": ["fa", "resume-review", "premium-user"],
  "meta": {
    "user_tier": "premium",
    "resume_length_pages": 2,
    "retry_count": 0
  }
}
```

## Client Library Requirements

All client libraries must:
1. Accept all schema fields as parameters
2. Auto-populate `id` and `timestamp_utc` if not provided
3. Validate enums (`status`, `environment`, `request_role`)
4. Truncate content previews to recommended limits
5. Support batch sending for efficiency
6. Handle network errors with retries
7. Provide async/background logging to avoid blocking

## Querying Patterns

### Get recent errors
```sql
SELECT app_name, model_name, error_type, COUNT(*)
FROM llm_logs
WHERE status = 'error'
  AND timestamp_utc > NOW() - INTERVAL '24 hours'
GROUP BY app_name, model_name, error_type
ORDER BY COUNT(*) DESC;
```

### Cost by application
```sql
SELECT app_name,
       COUNT(*) as request_count,
       SUM(estimated_cost_usd) as total_cost,
       AVG(latency_ms) as avg_latency
FROM llm_logs
WHERE timestamp_utc > NOW() - INTERVAL '7 days'
GROUP BY app_name
ORDER BY total_cost DESC;
```

### Token usage trends
```sql
SELECT DATE_TRUNC('hour', timestamp_utc) as hour,
       provider_name,
       SUM(input_tokens) as input_tokens,
       SUM(output_tokens) as output_tokens
FROM llm_logs
WHERE timestamp_utc > NOW() - INTERVAL '24 hours'
GROUP BY hour, provider_name
ORDER BY hour DESC;
```

### Find slow requests
```sql
SELECT id, app_name, model_name, latency_ms,
       request_content_preview,
       timestamp_utc
FROM llm_logs
WHERE latency_ms > 5000
  AND timestamp_utc > NOW() - INTERVAL '1 day'
ORDER BY latency_ms DESC
LIMIT 20;
```

## Schema Evolution

This schema is designed to be extensible via:

1. **New columns**: Add optional fields with `ALTER TABLE` (non-breaking)
2. **Meta field**: Store custom data without schema changes
3. **Tags**: Flexible categorization without new columns
4. **Separate tables**: For advanced features (prompt versions, evaluations)

## Version History

- **v1.0** (2025-01): Initial schema
