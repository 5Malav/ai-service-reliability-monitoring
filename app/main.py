import logging
import os

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from app.middleware.request_context import get_request_id, request_context_middleware
from app.observability.logging_config import setup_logging
from app.schemas.request import AskRequest, AskResponse
from app.services.ai_service import UnsupportedQuestionError, process_question
from app.services.sales_service import SalesServiceError

setup_logging(os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Service Reliability Monitoring", version="0.1.0")
app.middleware("http")(request_context_middleware)


def error_response(status_code: int, error_type: str, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "request_id": get_request_id(),
            "status": "error",
            "error": {"type": error_type, "message": message},
        },
    )


@app.exception_handler(RequestValidationError)
async def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    problems = [f"{error['loc'][-1]}: {error['msg']}" for error in exc.errors()]
    return error_response(422, "validation_error", "; ".join(problems))


@app.exception_handler(UnsupportedQuestionError)
async def handle_unsupported_question(request: Request, exc: UnsupportedQuestionError) -> JSONResponse:
    return error_response(
        400,
        "unsupported_question",
        "Supported questions: sales report, total sales, top product.",
    )


@app.exception_handler(SalesServiceError)
async def handle_sales_service_error(request: Request, exc: SalesServiceError) -> JSONResponse:
    logger.error("sales_service_unavailable", extra={"fields": {"reason": str(exc)}})
    return error_response(503, "service_unavailable", "Sales data is temporarily unavailable. Please retry later.")


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "AI Service Reliability Monitoring is running"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy"}


@app.post("/ask")
def ask(request: AskRequest) -> AskResponse:
    answer = process_question(request.question)
    return AskResponse(request_id=get_request_id(), status="success", response=answer)


@app.get("/metrics")
def metrics() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)