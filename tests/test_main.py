import pytest

from chatbot.main import get_app


def test_missing_index_explains_what_to_do(tmp_path, monkeypatch):
    monkeypatch.setenv("INDEX_PATH", str(tmp_path / "nope.json"))
    with pytest.raises(SystemExit, match="docs-chatbot ingest"):
        get_app()
