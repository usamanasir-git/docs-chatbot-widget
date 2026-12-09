"""Settings from environment variables (see .env.example)."""

import os
from dataclasses import dataclass, field


def _list(value: str) -> list[str]:
    return [v.strip() for v in value.split(",") if v.strip()]


@dataclass
class Config:
    allowed_origins: list[str] = field(default_factory=lambda: ["http://localhost:8000", "http://127.0.0.1:8000"])
    contact_url: str = ""
    index_path: str = "index.json"
    model: str = "claude-opus-5-5"
    effort: str = "low"
    rate_per_minute: int = 10
    daily_limit: int = 500
    min_score: float = 0.5
    trust_proxy: bool = False

    @classmethod
    def from_env(cls) -> "Config":
        e = os.environ.get
        base = cls()
        return cls(
            allowed_origins=_list(e("ALLOWED_ORIGINS", "")) or base.allowed_origins,
            contact_url=e("CONTACT_URL", ""),
            index_path=e("INDEX_PATH", "index.json"),
            model=e("CLAUDE_MODEL", base.model),
            effort=e("CLAUDE_EFFORT", base.effort),
            rate_per_minute=int(e("RATE_PER_MINUTE", "10")),
            daily_limit=int(e("DAILY_LIMIT", "500")),
            min_score=float(e("MIN_SCORE", "0.5")),
            trust_proxy=e("TRUST_PROXY", "") in ("1", "true", "yes"),
        )
