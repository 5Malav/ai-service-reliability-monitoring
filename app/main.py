
from fastapi import FastAPI
from app.schemas.request import AskRequest

app = FastAPI(title = "AI Service Reliability Monitoring is running")

@app.get("/")
def root() -> dict[str,str]:
    return {"message":"AI Service Reliability Monitoring is running"}


@app.post("/ask")
def ask(request:AskRequest)-> dict[str,str]:
    return {"status":"received","question":request.question}
