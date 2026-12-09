from chatbot.guard import DailyCap, RateLimiter, origin_allowed


def test_rate_limit_per_key_with_window():
    t = [0.0]
    rl = RateLimiter(per_minute=2, clock=lambda: t[0])
    assert rl.allow("ip1") and rl.allow("ip1")
    assert not rl.allow("ip1")
    assert rl.allow("ip2")
    t[0] = 61
    assert rl.allow("ip1")


def test_daily_cap_resets_next_day():
    day = ["2026-12-09"]
    cap = DailyCap(limit=2, today=lambda: day[0])
    assert cap.take() and cap.take() and not cap.take()
    day[0] = "2026-12-10"
    assert cap.take()


def test_origins():
    allowed = ["https://brightdesk.example", "http://localhost:8000"]
    assert origin_allowed("https://brightdesk.example", allowed)
    assert not origin_allowed("https://evil.example", allowed)
    assert not origin_allowed(None, allowed)
    assert origin_allowed("https://anything.example", ["*"])
