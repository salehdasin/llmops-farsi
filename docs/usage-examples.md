# Usage Examples

This document provides realistic examples of using **llmops-farsi** in Persian-language applications.

## Example 1: Resume Review Bot

**Scenario**: A job portal offers an AI-powered resume review service. Users upload their resumes, and an LLM provides feedback in Persian.

### Application Details
- **Name**: `resume-bot`
- **Provider**: OpenAI (GPT-4)
- **User Journey**: User uploads resume → System extracts text → LLM provides feedback → User sees suggestions
- **Privacy Concerns**: Resumes contain PII (names, emails, phones) - must be redacted

### Python Integration

```python
import openai
from llmops_farsi import LLMLogger
import time
import re

# Initialize logger
logger = LLMLogger(
    api_url="http://localhost:8000",
    api_key="your-api-key",
    app_name="resume-bot",
    environment="production"
)

def redact_pii(text: str) -> str:
    """Remove emails, phone numbers, national IDs"""
    text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL]', text)
    text = re.sub(r'\b\d{10,11}\b', '[PHONE]', text)
    text = re.sub(r'\b\d{10}\b', '[NATIONAL_ID]', text)
    return text

async def review_resume(user_id: str, resume_text: str, session_id: str):
    """Review a resume and log the interaction"""

    # Prepare prompt
    system_prompt = """شما یک مشاور شغلی حرفه‌ای هستید. رزومه کاربر را بررسی کنید و پیشنهادات سازنده برای بهبود آن ارائه دهید.

روی این موارد تمرکز کنید:
- ساختار و قالب‌بندی
- محتوا و کامل بودن اطلاعات
- مهارت‌های فنی و تجربیات کاری
- نکات املایی و دستوری
"""

    user_prompt = f"لطفاً این رزومه را بررسی کنید:\n\n{resume_text}"

    # Track timing
    start_time = time.time()

    try:
        # Call OpenAI
        response = await openai.ChatCompletion.acreate(
            model="gpt-4-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=2000
        )

        # Calculate metrics
        latency_ms = int((time.time() - start_time) * 1000)
        assistant_message = response.choices[0].message.content
        input_tokens = response.usage.prompt_tokens
        output_tokens = response.usage.completion_tokens

        # Log to llmops-farsi (with PII redaction)
        await logger.log_async(
            user_id=f"hash:{hash(user_id)}",  # Hash user ID
            session_id=session_id,
            request_role="user",
            request_content_preview=redact_pii(user_prompt[:500]),  # Redact PII
            request_language="fa",
            response_content_preview=assistant_message[:1000],
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            model_name="gpt-4-turbo",
            provider_name="openai",
            temperature=0.7,
            max_tokens=2000,
            latency_ms=latency_ms,
            estimated_cost_usd=calculate_cost(input_tokens, output_tokens, "gpt-4-turbo"),
            status="success",
            tags=["fa", "resume-review", "premium"],
            meta={
                "resume_length": len(resume_text),
                "user_tier": "premium"
            }
        )

        return assistant_message

    except openai.error.RateLimitError as e:
        latency_ms = int((time.time() - start_time) * 1000)

        # Log rate limit error
        await logger.log_async(
            user_id=f"hash:{hash(user_id)}",
            session_id=session_id,
            request_role="user",
            request_content_preview=redact_pii(user_prompt[:500]),
            model_name="gpt-4-turbo",
            provider_name="openai",
            latency_ms=latency_ms,
            status="rate_limited",
            error_type="RateLimitError",
            error_message=str(e),
            http_status_code=429,
            tags=["fa", "resume-review", "error"]
        )
        raise

def calculate_cost(input_tokens: int, output_tokens: int, model: str) -> float:
    """Calculate estimated cost based on model pricing"""
    # GPT-4 Turbo pricing (as of 2025)
    if model == "gpt-4-turbo":
        input_cost = (input_tokens / 1000) * 0.01
        output_cost = (output_tokens / 1000) * 0.03
        return input_cost + output_cost
    return 0.0

# Usage
if __name__ == "__main__":
    import asyncio

    sample_resume = """
    علی احمدی
    توسعه‌دهنده نرم‌افزار

    تجربیات کاری:
    - شرکت فناوری XYZ (1400-1403): توسعه‌دهنده ارشد Python
    - استارتاپ ABC (1398-1400): برنامه‌نویس بک‌اند

    مهارت‌ها:
    - Python, Django, FastAPI
    - PostgreSQL, Redis
    - Docker, Kubernetes
    """

    asyncio.run(review_resume(
        user_id="user_12345",
        resume_text=sample_resume,
        session_id="sess_abc123"
    ))
```

### Expected Dashboard Insights

After running for a week, the web console shows:
- **Total requests**: 1,247
- **Success rate**: 94.3%
- **Average latency**: 1,850ms
- **Total cost**: $12.34
- **Errors**: Mostly rate limits during peak hours (9-11 AM)
- **Recommendation**: Upgrade to higher rate limit tier

---

## Example 2: Business Intelligence Assistant

**Scenario**: A retail company has a chatbot that answers employees' questions about sales data, inventory, and performance metrics in Persian.

### Application Details
- **Name**: `bi-assistant`
- **Provider**: Anthropic (Claude)
- **User Journey**: Employee asks "فروش ماه گذشته چقدر بود؟" → System queries database → Formats results → LLM generates natural response
- **Challenge**: Track which questions are slow or fail to help improve the system

### Node.js Integration with Express

```typescript
// bi-assistant/src/index.ts
import express from 'express';
import Anthropic from '@anthropic-ai/sdk';
import { LLMLogger } from '@llmops-farsi/node-logger';
import { v4 as uuidv4 } from 'uuid';

const app = express();
app.use(express.json());

const anthropic = new Anthropic({
  apiKey: process.env.ANTHROPIC_API_KEY,
});

const logger = new LLMLogger({
  apiUrl: process.env.LLMOPS_API_URL || 'http://localhost:8000',
  apiKey: process.env.LLMOPS_API_KEY!,
  appName: 'bi-assistant',
  environment: process.env.NODE_ENV || 'development',
});

// Middleware to log all LLM requests
app.post('/api/chat', async (req, res) => {
  const { message, userId, sessionId } = req.body;
  const requestId = uuidv4();
  const startTime = Date.now();

  try {
    // System prompt with context about available data
    const systemPrompt = `شما دستیار هوشمند تحلیل داده‌های فروش هستید. به سؤالات کاربران درباره فروش، موجودی، و عملکرد پاسخ دهید.

داده‌های موجود:
- فروش روزانه، ماهانه، سالانه
- موجودی کالاها
- عملکرد فروشندگان
- تحلیل مشتریان

اگر سؤالی خارج از حوزه شما است، به کاربر اطلاع دهید.`;

    // Call Claude
    const response = await anthropic.messages.create({
      model: 'claude-3-opus-20240229',
      max_tokens: 1024,
      temperature: 0.3,
      system: systemPrompt,
      messages: [
        { role: 'user', content: message }
      ],
    });

    const latencyMs = Date.now() - startTime;
    const assistantMessage = response.content[0].text;

    // Calculate cost (Claude Opus pricing)
    const inputTokens = response.usage.input_tokens;
    const outputTokens = response.usage.output_tokens;
    const estimatedCost = (inputTokens / 1_000_000) * 15 + (outputTokens / 1_000_000) * 75;

    // Log to llmops-farsi
    await logger.log({
      userId: `hash:${hashUserId(userId)}`,
      sessionId,
      requestId,
      requestRole: 'user',
      requestContentPreview: message.substring(0, 500),
      requestLanguage: detectLanguage(message),
      responseContentPreview: assistantMessage.substring(0, 1000),
      inputTokens,
      outputTokens,
      modelName: 'claude-3-opus-20240229',
      providerName: 'anthropic',
      temperature: 0.3,
      maxTokens: 1024,
      latencyMs,
      estimatedCostUsd: estimatedCost,
      status: 'success',
      tags: ['fa', 'bi-query', 'sales-data'],
      meta: {
        questionType: classifyQuestion(message),
        responseLength: assistantMessage.length,
      },
    });

    res.json({
      response: assistantMessage,
      requestId,
    });

  } catch (error: any) {
    const latencyMs = Date.now() - startTime;

    // Log error
    await logger.log({
      userId: `hash:${hashUserId(userId)}`,
      sessionId,
      requestId,
      requestRole: 'user',
      requestContentPreview: message.substring(0, 500),
      modelName: 'claude-3-opus-20240229',
      providerName: 'anthropic',
      latencyMs,
      status: 'error',
      errorType: error.constructor.name,
      errorMessage: error.message,
      httpStatusCode: error.status,
      tags: ['fa', 'bi-query', 'error'],
    });

    res.status(500).json({
      error: 'خطا در پردازش درخواست',
      requestId,
    });
  }
});

function hashUserId(userId: string): string {
  const crypto = require('crypto');
  return crypto.createHash('sha256').update(userId).digest('hex').substring(0, 16);
}

function detectLanguage(text: string): string {
  // Simple Persian detection
  const persianChars = text.match(/[\u0600-\u06FF]/g);
  if (persianChars && persianChars.length > text.length * 0.3) {
    return 'fa';
  }
  return 'en';
}

function classifyQuestion(text: string): string {
  if (text.includes('فروش') || text.includes('sales')) return 'sales-query';
  if (text.includes('موجودی') || text.includes('inventory')) return 'inventory-query';
  if (text.includes('عملکرد') || text.includes('performance')) return 'performance-query';
  return 'general-query';
}

app.listen(3000, () => {
  console.log('BI Assistant running on port 3000');
});
```

### Sample Questions & Insights

**Common questions logged**:
1. "فروش ماه گذشته چقدر بود؟" (How much was last month's sales?)
2. "بهترین فروشنده کیست؟" (Who is the top salesperson?)
3. "موجودی محصول X چقدر است؟" (What's the inventory for product X?)
4. "چرا فروش این هفته کم شده؟" (Why have sales decreased this week?)

**Dashboard insights**:
- **Peak usage**: 2-4 PM (after lunch, when managers review reports)
- **Slowest queries**: Questions requiring complex data aggregation (>3 seconds)
- **Error pattern**: Database timeout errors when asking about historical data (>6 months ago)
- **Action**: Add caching layer for historical aggregates

---

## Example 3: Customer Support Chatbot

**Scenario**: An e-commerce site has a Persian chatbot that helps customers with order tracking, returns, and product questions.

### Application Details
- **Name**: `support-bot`
- **Provider**: Multiple (GPT-3.5 for simple queries, GPT-4 for complex issues)
- **Scale**: ~500 conversations/day
- **Goal**: Track escalations to human agents and optimize cost

### Python Integration with LangChain

```python
from langchain.chat_models import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage
from llmops_farsi import LLMLogger, track_llm_call
import time

logger = LLMLogger(
    api_url="http://localhost:8000",
    api_key="support-bot-key",
    app_name="support-bot",
    environment="production"
)

class SupportBot:
    def __init__(self):
        # Use GPT-3.5 by default (cheaper)
        self.simple_model = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.5)
        # Use GPT-4 for complex issues
        self.complex_model = ChatOpenAI(model="gpt-4-turbo", temperature=0.7)

    def classify_complexity(self, question: str) -> str:
        """Determine if question is simple or complex"""
        simple_keywords = ["سفارش", "پیگیری", "وضعیت", "tracking", "order"]
        complex_keywords = ["مرجوع", "شکایت", "مشکل", "خراب", "return", "complaint"]

        if any(kw in question for kw in complex_keywords):
            return "complex"
        elif any(kw in question for kw in simple_keywords):
            return "simple"
        else:
            return "simple"  # Default to cheaper model

    @track_llm_call(logger)
    async def answer_question(self, user_id: str, question: str, session_id: str):
        """Answer customer question with appropriate model"""

        complexity = self.classify_complexity(question)
        model = self.complex_model if complexity == "complex" else self.simple_model

        system_message = SystemMessage(content="""شما دستیار پشتیبانی فروشگاه آنلاین هستید.

به سؤالات مشتریان درباره:
- پیگیری سفارش
- مرجوع کردن محصول
- مشکلات محصول
- سؤالات عمومی

پاسخ دهید. اگر نیاز به بررسی بیشتر است، به کارشناس انسانی ارجاع دهید.""")

        human_message = HumanMessage(content=question)

        start_time = time.time()

        try:
            response = await model.agenerate([[system_message, human_message]])
            latency_ms = int((time.time() - start_time) * 1000)

            answer = response.generations[0][0].text

            # Detect if escalation is needed
            escalation_phrases = ["ارجاع به کارشناس", "نیاز به بررسی بیشتر", "escalate"]
            needs_escalation = any(phrase in answer for phrase in escalation_phrases)

            # The @track_llm_call decorator automatically logs, but we can add custom metadata
            return {
                "answer": answer,
                "model_used": model.model_name,
                "complexity": complexity,
                "needs_escalation": needs_escalation,
                "latency_ms": latency_ms
            }

        except Exception as e:
            # Error is automatically logged by decorator
            raise

# Usage
bot = SupportBot()

# Example conversation
async def handle_support_request():
    questions = [
        "سفارش من کجاست؟ کد پیگیری: 12345",
        "محصولی که خریدم خراب است. می‌خواهم پس بدهم.",
        "چطور می‌توانم آدرس تحویل را تغییر دهم؟"
    ]

    session_id = "support_sess_xyz"

    for i, q in enumerate(questions):
        result = await bot.answer_question(
            user_id="customer_789",
            question=q,
            session_id=session_id
        )
        print(f"Q{i+1}: {q}")
        print(f"A: {result['answer']}")
        print(f"Model: {result['model_used']}, Escalation: {result['needs_escalation']}\n")
```

### Cost Optimization Results

**Before llmops-farsi** (week 1):
- All queries used GPT-4
- Average cost per conversation: $0.15
- Weekly cost: ~$500

**After optimization** (week 4):
- 70% of queries use GPT-3.5 (simple questions)
- 30% use GPT-4 (complex issues)
- Average cost per conversation: $0.06
- Weekly cost: ~$210
- **Savings**: 58% reduction

**Additional insights from logs**:
- 15% of conversations require escalation to humans
- Most common issue: "سفارش نرسیده" (order not arrived) - 35% of queries
- Slowest responses: Return/refund questions (avg 3.2s)
- Action: Create templated responses for common scenarios

---

## Example 4: Using the Web Console

### Scenario: Debugging a Production Issue

**Problem**: Users report that the resume-bot is giving incomplete responses since yesterday.

**Steps**:

1. **Open Web Console** → Navigate to `http://localhost:3001`

2. **Filter logs**:
   - App: `resume-bot`
   - Date: Last 24 hours
   - Status: All

3. **Observations**:
   - Success rate dropped from 96% → 78%
   - Average response length decreased: 3,200 chars → 800 chars
   - Error messages: "max_tokens_reached" in meta field

4. **Root cause**: Recent code change set `max_tokens=500` instead of `2000`

5. **Fix**: Update configuration and redeploy

6. **Verify**: Check web console after 1 hour → success rate back to 95%

---

## Example 5: Cost Analysis

### Query: Which app is most expensive?

**SQL query** (via analytics endpoint or direct DB access):

```sql
SELECT
    app_name,
    COUNT(*) as total_requests,
    SUM(estimated_cost_usd) as total_cost,
    AVG(estimated_cost_usd) as avg_cost_per_request,
    SUM(input_tokens) as total_input_tokens,
    SUM(output_tokens) as total_output_tokens
FROM llm_logs
WHERE timestamp_utc > NOW() - INTERVAL '30 days'
GROUP BY app_name
ORDER BY total_cost DESC;
```

**Results**:

| App Name | Requests | Total Cost | Avg Cost/Request | Input Tokens | Output Tokens |
|----------|----------|------------|------------------|--------------|---------------|
| bi-assistant | 8,420 | $215.40 | $0.0256 | 2,450,000 | 1,120,000 |
| resume-bot | 1,247 | $12.34 | $0.0099 | 398,000 | 1,059,000 |
| support-bot | 14,230 | $8.52 | $0.0006 | 1,280,000 | 3,420,000 |

**Insights**:
- BI assistant uses expensive model (Claude Opus) → consider switching to Sonnet for routine queries
- Support bot is very efficient → keep current setup
- Resume bot has high output tokens → good (detailed feedback), but verify not generating repetitive content

---

## Summary

These examples demonstrate:

1. **Privacy-aware logging** with PII redaction
2. **Multi-provider support** (OpenAI, Anthropic)
3. **Cost tracking and optimization**
4. **Error monitoring and debugging**
5. **Performance analysis** (latency, token usage)
6. **Persian-specific use cases**

For more details, see:
- [Log Schema Documentation](./log-schema.md)
- [Client Library Reference](../clients/python-logger/README.md)
- [API Documentation](../apps/collector-api/README.md)
