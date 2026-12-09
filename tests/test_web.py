import json

from fastapi.testclient import TestClient

from chatbot.answer import DemoAnswerer
from chatbot.config import Config
from chatbot.search import Index
from chatbot.web import create_app
from tests.fakes import CHUNKS

ORIGIN = "https://brightdesk.example"


class Scripted:
    def __init__(self, deltas, end="end_turn"):
        self.deltas, self.end, self.calls = deltas, end, 0

    def stream(self, question, history, hits):
        self.calls += 1
        for d in self.deltas:
            yield ("delta", d)
        yield ("end", self.end)


def client(answerer=None, **cfg):
    c = Config(allowed_origins=[ORIGIN], contact_url="https://brightdesk.example/contact", **cfg)
    return TestClient(create_app(c, Index(CHUNKS), answerer or Scripted(["Yes [1]. See also [7]."])))


def events(resp):
    out = []
    for block in resp.text.strip().split("\n\n"):
        lines = dict(ln.split(": ", 1) for ln in block.splitlines())
        out.append((lines["event"], json.loads(lines["data"])))
    return out


def ask(c, q="Can I get a refund?", origin=ORIGIN, **extra):
    return c.post("/api/chat", json={"question": q, "history": [], **extra}, headers={"Origin": origin})


def test_streams_answer_then_only_real_sources():
    r = ask(client())
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/event-stream")
    ev = events(r)
    assert ev[0] == ("delta", {"text": "Yes [1]. See also [7]."})
    assert ev[1] == ("sources", {"sources": [
        {"n": 1, "title": "Billing › Refunds", "url": "https://help.brightdesk.example/billing#refunds"}]})
    assert ev[-1][0] == "done"


def test_unknown_origin_is_refused():
    r = ask(client(), origin="https://evil.example")
    assert r.status_code == 403


def test_cors_header_for_allowed_origin():
    assert ask(client()).headers["access-control-allow-origin"] == ORIGIN


def test_nothing_relevant_means_no_model_call():
    a = Scripted(["should not run"])
    ev = events(ask(client(a), q="What's the weather in Lima?"))
    assert a.calls == 0
    assert "couldn't find" in ev[0][1]["text"] and "brightdesk.example/contact" in ev[0][1]["text"]


def test_rate_limit(tmp_path):
    c = client(rate_per_minute=2)
    assert ask(c).status_code == 200 and ask(c).status_code == 200
    assert ask(c).status_code == 429


def test_daily_cap_gives_polite_busy_reply():
    a = Scripted(["x"])
    c = client(a, daily_limit=1)
    ask(c)
    ev = events(ask(c))
    assert a.calls == 1 and "busy" in ev[0][1]["text"]


def test_question_limits():
    c = client()
    assert ask(c, q="").status_code == 422
    assert ask(c, q="x" * 501).status_code == 422


def test_widget_and_demo_are_served():
    c = client(answerer=DemoAnswerer())
    w = c.get("/widget.js")
    assert w.status_code == 200 and "javascript" in w.headers["content-type"]
    assert "data-api" in c.get("/demo/").text or "widget.js" in c.get("/demo/").text
