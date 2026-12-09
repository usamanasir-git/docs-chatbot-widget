"""docs-chatbot ingest | serve | demo"""

import argparse
from pathlib import Path

from .config import Config


def _fetch(url: str) -> str:
    import httpx

    r = httpx.get(url, timeout=20, follow_redirects=True, headers={"User-Agent": "docs-chatbot-widget/0.1"})
    r.raise_for_status()
    return r.text


def run(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="docs-chatbot", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    i = sub.add_parser("ingest", help="build the search index from your docs")
    src = i.add_mutually_exclusive_group(required=True)
    src.add_argument("--folder", help="folder of .md / .html files")
    src.add_argument("--sitemap", help="sitemap URL; only pages on the same host are fetched")
    i.add_argument("--base-url", default="", help="public URL of the folder, so sources link to the live pages")
    i.add_argument("--limit", type=int, default=200, help="max pages to fetch from a sitemap")
    i.add_argument("--out", default="index.json")

    s = sub.add_parser("serve", help="run the chat API and serve widget.js")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8000)

    d = sub.add_parser("demo", help="a fictional help centre with the widget on it: http://localhost:8000/demo/")
    d.add_argument("--port", type=int, default=8000)
    d.add_argument("--no-ai", action="store_true", help="demo mode even if a Claude key is set")
    a = p.parse_args(argv)

    from .ingest import crawl_sitemap, load_folder
    from .main import load_index, make_answerer
    from .search import Index

    if a.cmd == "ingest":
        chunks = load_folder(a.folder, a.base_url) if a.folder else crawl_sitemap(a.sitemap, _fetch, a.limit)
        if not chunks:
            raise SystemExit("No content found. Check the folder or sitemap.")
        Index(chunks).save(a.out)
        print(f"Indexed {len(chunks)} sections from {len({c.url.split('#')[0] for c in chunks})} pages -> {a.out}")
        return

    import uvicorn

    from .web import STATIC, create_app

    cfg = Config.from_env()
    if a.cmd == "serve":
        app = create_app(cfg, load_index(cfg.index_path), make_answerer(cfg))
        uvicorn.run(app, host=a.host, port=a.port)
    else:
        base = f"http://localhost:{a.port}"
        cfg.allowed_origins = [base, f"http://127.0.0.1:{a.port}"]
        index = Index(load_folder(Path(STATIC) / "demo", f"{base}/demo"))
        answerer = make_answerer(cfg, force_demo=a.no_ai)
        mode = "Claude" if type(answerer).__name__ == "ClaudeAnswerer" else "demo mode (no AI key)"
        print(f"Open {base}/demo/ and click the chat button. Answering with: {mode}")
        uvicorn.run(create_app(cfg, index, answerer), host="127.0.0.1", port=a.port)
