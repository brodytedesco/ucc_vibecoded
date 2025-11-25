#!/usr/bin/env python3
"""Minimal FastAPI server to query the persisted RAG index."""

from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from rag.pipeline import (
    DEFAULT_EMBED_BACKEND,
    DEFAULT_PERSIST_DIR,
    run_query,
)


app = FastAPI(title="UCC RAG API", version="0.1.0")


class QueryRequest(BaseModel):
    question: str
    top_k: int = 5
    embed_backend: str = DEFAULT_EMBED_BACKEND
    use_llm: bool = False
    persist_dir: Path = DEFAULT_PERSIST_DIR


@app.post("/query")
def query_endpoint(body: QueryRequest):
    try:
        result = run_query(
            persist_dir=body.persist_dir,
            question=body.question,
            top_k=body.top_k,
            embed_backend=body.embed_backend,
            use_llm=body.use_llm,
        )
        return result
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
