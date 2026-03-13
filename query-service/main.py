from fastapi import FastAPI
from pydantic import BaseModel
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import OllamaEmbeddings
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

app = FastAPI()
CHROMA_PATH = "../ingestion-service/chroma_db"

class Query(BaseModel):
    question: str

@app.post("/query")
async def query(q: Query):
    embeddings = OllamaEmbeddings(model="phi3.5")
    vectorstore = Chroma(persist_directory=CHROMA_PATH, embedding_function=embeddings)
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

    llm = OllamaLLM(model="phi3.5")

    prompt = PromptTemplate.from_template(
        "Use only the context below to answer. If the answer isn't in the context, say 'I don't know'.\n\nContext: {context}\n\nQuestion: {question}"
    )

    chain = (
        {"context": retriever, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    result = chain.invoke(q.question)
    return {"answer": result}

@app.get("/health")
def health(): return {"service": "query", "status": "ok"}