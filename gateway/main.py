from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
import httpx

app = FastAPI()
INGESTION_URL = "http://localhost:8001"
QUERY_URL = "http://localhost:8002"

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    content = await file.read()
    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(
            f"{INGESTION_URL}/ingest",
            files={"file": (file.filename, content, "application/pdf")}
        )
    return resp.json()

class Query(BaseModel):
    question: str

@app.post("/ask")
async def ask(q: Query):
    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(f"{QUERY_URL}/query", json={"question": q.question})
    return resp.json()

@app.get("/health")
def health(): return {"service": "gateway", "status": "ok"}
