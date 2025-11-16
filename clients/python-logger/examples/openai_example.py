"""
Example: Logging OpenAI API calls with LLMOps Farsi

This example shows how to integrate the logger with OpenAI's Python SDK.
"""
import asyncio
import time
from llmops_farsi import LLMLogger, Environment, LogStatus

# Mock OpenAI for demonstration (replace with actual openai import)
class MockOpenAI:
    """Mock OpenAI client for demonstration"""

    class Usage:
        def __init__(self):
            self.prompt_tokens = 320
            self.completion_tokens = 850
            self.total_tokens = 1170

    class Choice:
        class Message:
            def __init__(self):
                self.content = "رزومه شما نقاط قوت خوبی دارد، اما پیشنهاد می‌کنم در بخش مهارت‌های فنی جزئیات بیشتری اضافه کنید."

        def __init__(self):
            self.message = self.Message()

    class ChatCompletion:
        def __init__(self):
            self.choices = [MockOpenAI.Choice()]
            self.usage = MockOpenAI.Usage()
            self.model = "gpt-4-turbo"

    @staticmethod
    async def create(**kwargs):
        # Simulate API latency
        await asyncio.sleep(1.4)
        return MockOpenAI.ChatCompletion()


async def review_resume_with_logging(resume_text: str, user_id: str):
    """
    Review a resume using OpenAI and log the interaction.
    """
    # Initialize logger
    logger = LLMLogger(
        api_url="http://localhost:8000",
        api_key="dev-key-12345",
        app_name="resume-bot",
        environment=Environment.PRODUCTION,
        app_version="v2.1.0"
    )

    # Prepare prompt
    system_prompt = """شما یک مشاور شغلی حرفه‌ای هستید. رزومه کاربر را بررسی کنید و پیشنهادات سازنده ارائه دهید."""
    user_prompt = f"لطفاً این رزومه را بررسی کنید:\n\n{resume_text}"

    start_time = time.time()

    try:
        # Call OpenAI (using mock for demo)
        openai = MockOpenAI()
        response = await openai.create(
            model="gpt-4-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=2000
        )

        latency_ms = int((time.time() - start_time) * 1000)

        # Extract response
        assistant_message = response.choices[0].message.content
        input_tokens = response.usage.prompt_tokens
        output_tokens = response.usage.completion_tokens

        # Calculate cost (GPT-4 Turbo pricing)
        input_cost = (input_tokens / 1000) * 0.01
        output_cost = (output_tokens / 1000) * 0.03
        estimated_cost = input_cost + output_cost

        # Log to LLMOps Farsi
        await logger.log_async(
            user_id=f"hash:{hash(user_id)}",
            session_id="sess_example_123",
            request_role="user",
            request_content_preview=user_prompt[:500],
            request_language="fa",
            response_content_preview=assistant_message[:1000],
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            model_name="gpt-4-turbo",
            provider_name="openai",
            temperature=0.7,
            max_tokens=2000,
            latency_ms=latency_ms,
            estimated_cost_usd=estimated_cost,
            status=LogStatus.SUCCESS,
            tags=["fa", "resume-review", "premium"],
            meta={
                "resume_length": len(resume_text),
                "user_tier": "premium"
            }
        )

        # Flush logs
        await logger.flush_async()
        await logger.close_async()

        return assistant_message

    except Exception as e:
        latency_ms = int((time.time() - start_time) * 1000)

        # Log error
        await logger.log_async(
            user_id=f"hash:{hash(user_id)}",
            session_id="sess_example_123",
            request_role="user",
            request_content_preview=user_prompt[:500],
            model_name="gpt-4-turbo",
            provider_name="openai",
            latency_ms=latency_ms,
            status=LogStatus.ERROR,
            error_type=type(e).__name__,
            error_message=str(e),
            tags=["fa", "resume-review", "error"]
        )

        await logger.flush_async()
        await logger.close_async()

        raise


async def main():
    """Main example"""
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

    print("Calling OpenAI to review resume...")
    feedback = await review_resume_with_logging(
        resume_text=sample_resume,
        user_id="user_12345"
    )

    print("\nFeedback from AI:")
    print(feedback)
    print("\n✅ Log sent to LLMOps Farsi!")


if __name__ == "__main__":
    asyncio.run(main())
