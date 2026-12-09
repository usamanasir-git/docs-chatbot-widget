from contextlib import contextmanager
from types import SimpleNamespace

from chatbot.ingest import Chunk

CHUNKS = [
    Chunk("a", "Billing › Refunds", "https://help.brightdesk.example/billing#refunds",
          "We refund annual plans within 14 days of purchase. Monthly plans are not refunded."),
    Chunk("b", "Team › Invite", "https://help.brightdesk.example/team#invite",
          "Open Team, then Invite, and enter your colleagues' email addresses."),
]


class FakeClient:
    """Mimics client.messages.stream / client.beta.messages.stream."""

    def __init__(self, deltas, stop_reason="end_turn"):
        self.deltas, self.stop_reason, self.calls = deltas, stop_reason, []
        self.messages = SimpleNamespace(stream=self._stream("plain"))
        self.beta = SimpleNamespace(messages=SimpleNamespace(stream=self._stream("beta")))

    def _stream(self, kind):
        @contextmanager
        def stream(**kw):
            self.calls.append((kind, kw))
            yield SimpleNamespace(
                text_stream=iter(self.deltas),
                get_final_message=lambda: SimpleNamespace(stop_reason=self.stop_reason),
            )

        return stream
