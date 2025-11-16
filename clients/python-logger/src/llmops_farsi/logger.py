"""Main logger class for LLMOps Farsi"""
import asyncio
import logging
from typing import List, Optional
from queue import Queue
from threading import Thread, Event
import httpx

from .types import LogEntry, Environment, LogStatus

logger = logging.getLogger(__name__)


class LLMLogger:
    """
    Client for logging LLM interactions to LLMOps Farsi collector API.

    Supports both synchronous and asynchronous logging with automatic batching
    and retry logic.
    """

    def __init__(
        self,
        api_url: str,
        api_key: str,
        app_name: str,
        environment: Environment | str = Environment.DEV,
        app_version: Optional[str] = None,
        batch_size: int = 10,
        flush_interval: float = 5.0,
        max_retries: int = 3,
        timeout: float = 10.0,
        auto_flush: bool = True,
    ):
        """
        Initialize the LLM logger.

        Args:
            api_url: Base URL of the collector API (e.g., http://localhost:8000)
            api_key: API key for authentication
            app_name: Name of the application
            environment: Deployment environment (dev/staging/production)
            app_version: Version of the application (optional)
            batch_size: Number of logs to batch before sending
            flush_interval: Seconds between automatic flushes
            max_retries: Maximum number of retry attempts on failure
            timeout: HTTP request timeout in seconds
            auto_flush: Automatically flush logs in the background
        """
        self.api_url = api_url.rstrip("/")
        self.api_key = api_key
        self.app_name = app_name
        self.environment = Environment(environment) if isinstance(environment, str) else environment
        self.app_version = app_version
        self.batch_size = batch_size
        self.flush_interval = flush_interval
        self.max_retries = max_retries
        self.timeout = timeout

        # Batch queue
        self._queue: Queue[LogEntry] = Queue()
        self._async_queue: List[LogEntry] = []

        # Background flushing
        self._stop_event = Event()
        self._flush_thread: Optional[Thread] = None

        if auto_flush:
            self._start_background_flush()

        # HTTP clients (created lazily)
        self._sync_client: Optional[httpx.Client] = None
        self._async_client: Optional[httpx.AsyncClient] = None

    def _get_sync_client(self) -> httpx.Client:
        """Get or create synchronous HTTP client"""
        if self._sync_client is None:
            self._sync_client = httpx.Client(
                headers={"X-API-Key": self.api_key},
                timeout=self.timeout,
            )
        return self._sync_client

    async def _get_async_client(self) -> httpx.AsyncClient:
        """Get or create asynchronous HTTP client"""
        if self._async_client is None:
            self._async_client = httpx.AsyncClient(
                headers={"X-API-Key": self.api_key},
                timeout=self.timeout,
            )
        return self._async_client

    def log(self, **kwargs) -> None:
        """
        Log an LLM interaction (synchronous).

        Adds the log to a queue and sends in batches. Use flush() to send immediately.
        """
        # Set default app context
        kwargs.setdefault("app_name", self.app_name)
        kwargs.setdefault("environment", self.environment)
        if self.app_version:
            kwargs.setdefault("app_version", self.app_version)

        entry = LogEntry(**kwargs)
        self._queue.put(entry)

        # Auto-flush if batch size reached
        if self._queue.qsize() >= self.batch_size:
            self.flush()

    async def log_async(self, **kwargs) -> None:
        """
        Log an LLM interaction (asynchronous).

        Adds the log to a queue and sends in batches. Use flush_async() to send immediately.
        """
        # Set default app context
        kwargs.setdefault("app_name", self.app_name)
        kwargs.setdefault("environment", self.environment)
        if self.app_version:
            kwargs.setdefault("app_version", self.app_version)

        entry = LogEntry(**kwargs)
        self._async_queue.append(entry)

        # Auto-flush if batch size reached
        if len(self._async_queue) >= self.batch_size:
            await self.flush_async()

    def flush(self) -> bool:
        """
        Immediately send all queued logs (synchronous).

        Returns:
            True if successful, False otherwise
        """
        if self._queue.empty():
            return True

        # Collect all queued logs
        logs: List[LogEntry] = []
        while not self._queue.empty():
            try:
                logs.append(self._queue.get_nowait())
            except Exception:
                break

        if not logs:
            return True

        return self._send_batch(logs)

    async def flush_async(self) -> bool:
        """
        Immediately send all queued logs (asynchronous).

        Returns:
            True if successful, False otherwise
        """
        if not self._async_queue:
            return True

        logs = self._async_queue.copy()
        self._async_queue.clear()

        return await self._send_batch_async(logs)

    def _send_batch(self, logs: List[LogEntry]) -> bool:
        """Send a batch of logs synchronously"""
        payload = {"logs": [log.to_dict() for log in logs]}

        for attempt in range(self.max_retries):
            try:
                client = self._get_sync_client()
                response = client.post(
                    f"{self.api_url}/v1/logs",
                    json=payload,
                )
                response.raise_for_status()
                logger.debug(f"Successfully sent {len(logs)} logs")
                return True

            except httpx.HTTPError as e:
                logger.warning(
                    f"Failed to send logs (attempt {attempt + 1}/{self.max_retries}): {e}"
                )
                if attempt < self.max_retries - 1:
                    # Exponential backoff
                    import time
                    time.sleep(2 ** attempt)

        logger.error(f"Failed to send {len(logs)} logs after {self.max_retries} attempts")
        return False

    async def _send_batch_async(self, logs: List[LogEntry]) -> bool:
        """Send a batch of logs asynchronously"""
        payload = {"logs": [log.to_dict() for log in logs]}

        for attempt in range(self.max_retries):
            try:
                client = await self._get_async_client()
                response = await client.post(
                    f"{self.api_url}/v1/logs",
                    json=payload,
                )
                response.raise_for_status()
                logger.debug(f"Successfully sent {len(logs)} logs")
                return True

            except httpx.HTTPError as e:
                logger.warning(
                    f"Failed to send logs (attempt {attempt + 1}/{self.max_retries}): {e}"
                )
                if attempt < self.max_retries - 1:
                    # Exponential backoff
                    await asyncio.sleep(2 ** attempt)

        logger.error(f"Failed to send {len(logs)} logs after {self.max_retries} attempts")
        return False

    def _start_background_flush(self) -> None:
        """Start background thread for periodic flushing"""
        def flush_loop():
            while not self._stop_event.is_set():
                self._stop_event.wait(self.flush_interval)
                if not self._queue.empty():
                    try:
                        self.flush()
                    except Exception as e:
                        logger.error(f"Error in background flush: {e}")

        self._flush_thread = Thread(target=flush_loop, daemon=True)
        self._flush_thread.start()

    def close(self) -> None:
        """Close the logger and flush remaining logs"""
        # Stop background flushing
        if self._flush_thread:
            self._stop_event.set()
            self._flush_thread.join(timeout=5.0)

        # Flush remaining logs
        self.flush()

        # Close HTTP clients
        if self._sync_client:
            self._sync_client.close()

    async def close_async(self) -> None:
        """Close the logger and flush remaining logs (async)"""
        # Stop background flushing
        if self._flush_thread:
            self._stop_event.set()
            self._flush_thread.join(timeout=5.0)

        # Flush remaining logs
        await self.flush_async()

        # Close HTTP clients
        if self._async_client:
            await self._async_client.aclose()

    def __enter__(self):
        """Context manager support"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager support"""
        self.close()

    async def __aenter__(self):
        """Async context manager support"""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager support"""
        await self.close_async()
