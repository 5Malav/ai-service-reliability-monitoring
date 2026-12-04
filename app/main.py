
from fastapi import FastAPI

from app.schemas.request import AskRequest, AskResponse
from app.services.ai_service import process_question

app = FastAPI(title="AI Service Reliability Monitoring", version="0.1.0")


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "AI Service Reliability Monitoring is running"}


@app.post("/ask")
def ask(request: AskRequest) -> AskResponse:
    answer = process_question(request.question)
    return AskResponse(status="success", response=answer)

