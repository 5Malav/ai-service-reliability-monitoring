import os

from fastapi import FastAPI, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from app.middleware.request_context import get_request_id, request_context_middleware
from app.observability.logging_config import setup_logging
from app.schemas.request import AskRequest, AskResponse
from app.services.ai_service import process_question

setup_logging(os.getenv("LOG_LEVEL", "INFO"))

app = FastAPI(title="AI Service Reliability Monitoring", version="0.1.0")
app.middleware("http")(request_context_middleware)


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "AI Service Reliability Monitoring is running"}


@app.post("/ask")
def ask(request: AskRequest) -> AskResponse:
    answer = process_question(request.question)
    return AskResponse(request_id=get_request_id(), status="success", response=answer)


@app.get("/metrics")
def metrics() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
