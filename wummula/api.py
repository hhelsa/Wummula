"""FastAPI backend. Run locally: uvicorn wummula.api:app --reload --port 8000"""
from __future__ import annotations

from functools import lru_cache
from typing import Literal

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from .config import load_messages, load_resources, load_settings
from .logging_setup import logger
from .pipeline import Pipeline

settings = load_settings()

app = FastAPI(title="Wummula API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class Turn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=4000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=settings.max_message_chars)
    history: list[Turn] = Field(default_factory=list, max_length=50)
    mood: Literal["great", "good", "okay", "low", "very_low"] | None = None


@lru_cache(maxsize=1)
def get_pipeline() -> Pipeline:
    return Pipeline.from_settings(settings)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/api/resources")
def resources() -> dict:
    return {"resources": load_resources()}


@app.post("/api/chat")
def chat(req: ChatRequest):
    try:
        pipeline = get_pipeline()
        result = pipeline.respond(req.message, [t.model_dump() for t in req.history], req.mood)
        return result.to_dict()
    except Exception as exc:  # never leak internals; always point to help
        logger.error("chat failed: %s: %s", type(exc).__name__, exc)
        msgs = load_messages()
        return JSONResponse(
            status_code=503,
            content={
                "error": "service_unavailable",
                "reply": f"{msgs['fallback_error']['lg'].strip()}\n\n({msgs['fallback_error']['en'].strip()})",
                "resources": load_resources(),
            },
        )
