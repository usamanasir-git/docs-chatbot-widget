"""App factory for `uvicorn chatbot.main:get_app --factory` (used by the Docker image)."""

import os
from pathlib import Path

from fastapi import FastAPI

from .answer import ClaudeAnswerer, DemoAnswerer
from .config import Config
from .search import Index
from .web import create_app


def has_claude_credentials() -> bool:
    return any(os.environ.get(k) for k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_PROFILE"))


def make_answerer(cfg: Config, force_demo: bool = False):
    if force_demo or not has_claude_credentials():
        return DemoAnswerer()
    return ClaudeAnswerer(model=cfg.model, effort=cfg.effort)


def load_index(path: str) -> Index:
    if not Path(path).exists():
        raise SystemExit(f"No index found at {path}. Build it first with: docs-chatbot ingest --sitemap <url> "
                         "(or --folder <docs>)")
    return Index.load(path)


def get_app() -> FastAPI:
    cfg = Config.from_env()
    return create_app(cfg, load_index(cfg.index_path), make_answerer(cfg, os.environ.get("DEMO_MODE") == "1"))
