"""REST API.  Run from backend/:  uvicorn rag.api:app --reload
Interactive docs: http://localhost:8000/docs
"""
import os
from typing import Literal

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from rag.generate import answer
from rag.retrieve import retrieve, stats

app = FastAPI(title="Test-Log Troubleshooting Assistant")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    doc_type: Literal["doc", "log"] | None = None  # None = search both
    k: int = Field(default=5, ge=1, le=20)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/stats")
def get_stats():
    return {"stored": stats()}


@app.post("/ask")
def ask(req: AskRequest):
    hits = retrieve(req.question, k=req.k, doc_type=req.doc_type)
    return {"answer": answer(req.question, hits), "sources": hits}
