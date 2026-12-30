"""HTTP API."""

import logging
from functools import lru_cache

from fastapi import Depends, FastAPI, HTTPException, UploadFile
from pydantic import BaseModel, Field

from app.qa import answer
from app.service import add_pdf, load_samples
from app.store import Store

log = logging.getLogger("askmydocs")
app = FastAPI(title="AskMyDocs")


@lru_cache
def get_store():
    return Store()


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)


class Citation(BaseModel):
    source: str
    page: int
    chunk: str


class AskResponse(BaseModel):
    answer: str
    citations: list[Citation]
    latency_ms: int


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/documents")
def documents(store=Depends(get_store)):
    return store.documents()


@app.post("/load-samples")
def samples(store=Depends(get_store)):
    return load_samples(store)


@app.post("/upload")
def upload(files: list[UploadFile], store=Depends(get_store)):
    if len(files) > 10:
        raise HTTPException(400, "Upload at most 10 files")
    try:
        return {f.filename: add_pdf(store, f.filename, f.file.read()) for f in files}
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/ask", response_model=AskResponse)
def ask(body: AskRequest, store=Depends(get_store)):
    if not store.ids:
        raise HTTPException(409, "No documents indexed yet")
    try:
        return answer(store, body.question)
    except RuntimeError as exc:
        log.exception("ask failed")
        raise HTTPException(503, str(exc)) from exc
    except Exception as exc:
        log.exception("ask failed")
        raise HTTPException(503, "Answer service unavailable") from exc
