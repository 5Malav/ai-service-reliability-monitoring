
from fastapi import FastAPI

app = FastAPI(title = "AI Service Reliability Monitoring is running")

@app.get("/")
def root() -> dict[str,str]:
    return {"message":"AI Service Reliability Monitoring is running"}