import logging
import re
import time
import uuid
from collections.abc import Awaitable, Callable
from contextvars import ContextVar

from fastapi import Request, Response

logger = logging.getLogger(__name__)

REQUEST_ID_HEADER = "X-Request-ID"
VALID_REQUEST_ID = re.compile(r"^[A-Za-z0-9._-]{1,64}$")

request_id_var: ContextVar[str] = ContextVar("request_id", default="-")


def get_request_id() -> str:
    return request_id_var.get()


def resolve_request_id(incoming_id: str | None) -> str:
    if incoming_id and VALID_REQUEST_ID.match(incoming_id):
        return incoming_id
    return str(uuid.uuid4())


async def request_context_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    request_id = resolve_request_id(request.headers.get(REQUEST_ID_HEADER))
    token = request_id_var.set(request_id)
    start_time = time.perf_counter()
    try:
        response = await call_next(request)
        latency_ms = round((time.perf_counter() - start_time) * 1000, 2)
        level = logging.WARNING if response.status_code >= 400 else logging.INFO
        logger.log(
            level,
            "request_completed",
            extra={
                "fields": {
                    "method": request.method,
                    "endpoint": request.url.path,
                    "status_code": response.status_code,
                    "latency_ms": latency_ms,
                }
            },
        )
        response.headers[REQUEST_ID_HEADER] = request_id
        return response
    except Exception:
        latency_ms = round((time.perf_counter() - start_time) * 1000, 2)
        logger.exception(
            "request_failed",
            extra={
                "fields": {
                    "method": request.method,
                    "endpoint": request.url.path,
                    "status_code": 500,
                    "latency_ms": latency_ms,
                }
            },
        )
        raise
    finally:
        request_id_var.reset(token)
