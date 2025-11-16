"""Decorators for automatic LLM call tracking"""
import asyncio
import functools
import time
from typing import Callable, Any, Optional

from .logger import LLMLogger
from .types import LogStatus


def track_llm_call(logger: LLMLogger, **log_defaults):
    """
    Decorator to automatically track LLM function calls.

    The decorated function should return a dict with keys:
    - response: The LLM response
    - input_tokens: Number of input tokens (optional)
    - output_tokens: Number of output tokens (optional)
    - model_name: Model used (optional, can be set in decorator)
    - provider_name: Provider used (optional, can be set in decorator)

    Or it can return just the response string, and metadata must be provided via log_defaults.

    Usage:
        @track_llm_call(logger, model_name="gpt-4", provider_name="openai")
        async def call_llm(prompt: str) -> dict:
            response = await openai.ChatCompletion.create(...)
            return {
                "response": response.choices[0].message.content,
                "input_tokens": response.usage.prompt_tokens,
                "output_tokens": response.usage.completion_tokens,
            }
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs) -> Any:
            start_time = time.time()
            status = LogStatus.SUCCESS
            error_type: Optional[str] = None
            error_message: Optional[str] = None
            result = None

            try:
                result = await func(*args, **kwargs)
                return result

            except Exception as e:
                status = LogStatus.ERROR
                error_type = type(e).__name__
                error_message = str(e)
                raise

            finally:
                latency_ms = int((time.time() - start_time) * 1000)

                # Extract metadata from result
                log_data = log_defaults.copy()
                log_data["latency_ms"] = latency_ms
                log_data["status"] = status

                if error_type:
                    log_data["error_type"] = error_type
                    log_data["error_message"] = error_message

                if result:
                    if isinstance(result, dict):
                        # Extract known fields from result
                        for key in ["input_tokens", "output_tokens", "model_name", "provider_name",
                                    "request_content_preview", "response_content_preview",
                                    "temperature", "max_tokens", "estimated_cost_usd"]:
                            if key in result:
                                log_data[key] = result[key]

                # Log asynchronously
                try:
                    await logger.log_async(**log_data)
                except Exception as log_error:
                    # Don't fail the main function if logging fails
                    import logging
                    logging.error(f"Failed to log LLM call: {log_error}")

        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs) -> Any:
            start_time = time.time()
            status = LogStatus.SUCCESS
            error_type: Optional[str] = None
            error_message: Optional[str] = None
            result = None

            try:
                result = func(*args, **kwargs)
                return result

            except Exception as e:
                status = LogStatus.ERROR
                error_type = type(e).__name__
                error_message = str(e)
                raise

            finally:
                latency_ms = int((time.time() - start_time) * 1000)

                # Extract metadata from result
                log_data = log_defaults.copy()
                log_data["latency_ms"] = latency_ms
                log_data["status"] = status

                if error_type:
                    log_data["error_type"] = error_type
                    log_data["error_message"] = error_message

                if result:
                    if isinstance(result, dict):
                        # Extract known fields from result
                        for key in ["input_tokens", "output_tokens", "model_name", "provider_name",
                                    "request_content_preview", "response_content_preview",
                                    "temperature", "max_tokens", "estimated_cost_usd"]:
                            if key in result:
                                log_data[key] = result[key]

                # Log synchronously
                try:
                    logger.log(**log_data)
                except Exception as log_error:
                    # Don't fail the main function if logging fails
                    import logging
                    logging.error(f"Failed to log LLM call: {log_error}")

        # Return async or sync wrapper based on function type
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper

    return decorator
