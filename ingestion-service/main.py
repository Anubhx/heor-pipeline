from fastapi import FastAPI, UploadFile, File
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_ollama import OllamaEmbeddings
import fitz
import tempfile, os

app = FastAPI()
CHROMA_PATH = "./chroma_db"

@app.post("/ingest")
async def ingest(file: UploadFile = File(...)):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    doc = fitz.open(tmp_path)
    text = "".join(page.get_text() for page in doc)
    os.unlink(tmp_path)

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_text(text)

    embeddings = OllamaEmbeddings(model="phi3.5")
    Chroma.from_texts(chunks, embeddings, persist_directory=CHROMA_PATH)

    return {"status": "ingested", "chunks": len(chunks)}

@app.get("/health")
def health(): return {"service": "ingestion", "status": "ok"}
