import logging
import re
import time
import uuid
from collections.abc import Awaitable, Callable
from contextvars import ContextVar

from fastapi import Request, Response
from fastapi.responses import JSONResponse

from app.observability.metrics import HTTP_REQUEST_DURATION_SECONDS, HTTP_REQUESTS_TOTAL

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


def get_endpoint_label(request: Request) -> str:
    route = request.scope.get("route")
    return getattr(route, "path", "unmatched")


def record_request_metrics(request: Request, status_code: int, latency_seconds: float) -> None:
    endpoint = get_endpoint_label(request)
    outcome = "success" if status_code < 400 else "failure"
    HTTP_REQUESTS_TOTAL.labels(
        method=request.method,
        endpoint=endpoint,
        status_code=str(status_code),
        outcome=outcome,
    ).inc()
    HTTP_REQUEST_DURATION_SECONDS.labels(
        method=request.method,
        endpoint=endpoint,
    ).observe(latency_seconds)


async def request_context_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    request_id = resolve_request_id(request.headers.get(REQUEST_ID_HEADER))
    token = request_id_var.set(request_id)
    start_time = time.perf_counter()
    try:
        response = await call_next(request)
        latency_seconds = time.perf_counter() - start_time
        record_request_metrics(request, response.status_code, latency_seconds)
        level = logging.WARNING if response.status_code >= 400 else logging.INFO
        logger.log(
            level,
            "request_completed",
            extra={
                "fields": {
                    "method": request.method,
                    "endpoint": request.url.path,
                    "status_code": response.status_code,
                    "latency_ms": round(latency_seconds * 1000, 2),
                }
            },
        )
        response.headers[REQUEST_ID_HEADER] = request_id
        return response
    except Exception:
        latency_seconds = time.perf_counter() - start_time
        record_request_metrics(request, 500, latency_seconds)
        logger.exception(
            "request_failed",
            extra={
                "fields": {
                    "method": request.method,
                    "endpoint": request.url.path,
                    "status_code": 500,
                    "latency_ms": round(latency_seconds * 1000, 2),
                }
            },
        )
        return JSONResponse(
            status_code=500,
            content={
                "request_id": request_id,
                "status": "error",
                "error": {"type": "internal_error", "message": "Something went wrong. Please retry later."},
            },
            headers={REQUEST_ID_HEADER: request_id},
        )
    finally:
        request_id_var.reset(token)