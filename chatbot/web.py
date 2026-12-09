"""HTTP API: POST /api/chat (Server-Sent Events), GET /widget.js, GET /demo/."""

import json
from collections.abc import Iterator
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .answer import cited_numbers
from .config import Config
from .guard import DailyCap, RateLimiter, origin_allowed
from .search import Index

STATIC = Path(__file__).parent / "static"


class Turn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=2000)


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    history: list[Turn] = Field(default_factory=list, max_length=20)


def sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def create_app(cfg: Config, index: Index, answerer) -> FastAPI:
    app = FastAPI(title="docs-chatbot-widget", docs_url=None, redoc_url=None)
    app.add_middleware(CORSMiddleware, allow_origins=cfg.allowed_origins, allow_methods=["POST"],
                       allow_headers=["content-type"])
    limiter, cap = RateLimiter(cfg.rate_per_minute), DailyCap(cfg.daily_limit)
    contact = f" You can reach the team here: {cfg.contact_url}" if cfg.contact_url else ""

    def client_ip(request: Request) -> str:
        fwd = request.headers.get("x-forwarded-for")
        if cfg.trust_proxy and fwd:
            return fwd.split(",")[0].strip()
        return request.client.host if request.client else "unknown"

    @app.post("/api/chat")
    def chat(body: ChatRequest, request: Request) -> StreamingResponse:
        if not origin_allowed(request.headers.get("origin"), cfg.allowed_origins):
            raise HTTPException(403, "origin not allowed")
        if not limiter.allow(client_ip(request)):
            raise HTTPException(429, "too many questions, please wait a minute")

        hits = [c for c, score in index.search(body.question, k=5) if score >= cfg.min_score]

        def run() -> Iterator[str]:
            if not hits:
                yield sse("delta", {"text": "Sorry, I couldn't find that in the docs." + contact})
            elif not cap.take():
                yield sse("delta", {"text": "I'm a bit busy right now, please try again later." + contact})
            else:
                answer = ""
                for kind, value in answerer.stream(body.question, [t.model_dump() for t in body.history], hits):
                    if kind == "delta":
                        answer += value
                        yield sse("delta", {"text": value})
                    elif kind == "replace":
                        answer = ""
                        yield sse("replace", {"text": value})
                sources = [{"n": n, "title": hits[n - 1].title, "url": hits[n - 1].url}
                           for n in cited_numbers(answer, len(hits))]
                yield sse("sources", {"sources": sources})
            yield sse("done", {})

        return StreamingResponse(run(), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

    @app.get("/widget.js")
    def widget() -> FileResponse:
        return FileResponse(STATIC / "widget.js", media_type="application/javascript",
                            headers={"Cache-Control": "public, max-age=300"})

    @app.get("/health")
    def health() -> dict:
        return {"ok": True, "chunks": len(index.chunks)}

    app.mount("/demo", StaticFiles(directory=STATIC / "demo", html=True), name="demo")
    return app
