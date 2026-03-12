import time
import uuid
import logging

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)


class RequestMiddleware(BaseHTTPMiddleware):
    """Correlation ID, request/response logging, and performance tracking."""

    async def dispatch(self, request: Request, call_next):
        correlation_id = request.headers.get(
            "X-Correlation-ID", str(uuid.uuid4())
        )
        request.state.correlation_id = correlation_id

        start_time = time.time()

        client = request.client.host if request.client else "unknown"
        logger.info(
            "Request: %s %s Client: %s",
            request.method,
            request.url.path,
            client,
            extra={"correlation_id": correlation_id},
        )

        try:
            response = await call_next(request)

            process_time = (time.time() - start_time) * 1000
            response.headers["X-Correlation-ID"] = correlation_id
            response.headers["X-Process-Time-Ms"] = f"{process_time:.2f}"

            logger.info(
                "Response: %s Duration: %.2fms",
                response.status_code,
                process_time,
                extra={"correlation_id": correlation_id},
            )

            return response

        except Exception as e:
            process_time = (time.time() - start_time) * 1000
            logger.error(
                "Request failed: %s Duration: %.2fms",
                e,
                process_time,
                extra={"correlation_id": correlation_id},
            )
            raise
