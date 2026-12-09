"""Abuse and cost limits for a public chat endpoint."""

import time
from collections import deque
from collections.abc import Callable
from datetime import UTC, datetime


class RateLimiter:
    """At most `per_minute` requests per key (usually the client IP) in any 60-second window."""

    def __init__(self, per_minute: int, clock: Callable[[], float] = time.monotonic):
        self.per_minute, self.clock = per_minute, clock
        self.hits: dict[str, deque[float]] = {}

    def allow(self, key: str) -> bool:
        now = self.clock()
        q = self.hits.setdefault(key, deque())
        while q and now - q[0] >= 60:
            q.popleft()
        if len(q) >= self.per_minute:
            return False
        q.append(now)
        if len(self.hits) > 10_000:  # forget idle visitors so memory stays bounded
            self.hits = {k: v for k, v in self.hits.items() if v and now - v[-1] < 60}
        return True


class DailyCap:
    """A hard ceiling on questions answered per UTC day: a cost circuit-breaker."""

    def __init__(self, limit: int, today: Callable[[], str] = lambda: datetime.now(UTC).date().isoformat()):
        self.limit, self.today = limit, today
        self.day, self.count = "", 0

    def take(self) -> bool:
        d = self.today()
        if d != self.day:
            self.day, self.count = d, 0
        if self.count >= self.limit:
            return False
        self.count += 1
        return True


def origin_allowed(origin: str | None, allowed: list[str]) -> bool:
    if "*" in allowed:
        return True
    return bool(origin) and origin.rstrip("/") in {a.rstrip("/") for a in allowed}
