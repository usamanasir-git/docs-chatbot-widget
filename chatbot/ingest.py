"""Turn docs (Markdown, HTML, or a sitemap) into small, citable chunks."""

import hashlib
import re
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree


@dataclass
class Chunk:
    id: str
    title: str
    url: str
    text: str

    def to_dict(self) -> dict:
        return asdict(self)


def slugify(heading: str) -> str:
    s = re.sub(r"[^\w\s-]", "", heading.lower()).strip()
    return re.sub(r"[\s]+", "-", s)


def _clean(text: str) -> str:
    lines = (re.sub(r"[ \t\r\f\v]+", " ", ln).strip() for ln in text.splitlines())
    return "\n".join(ln for ln in lines if ln)


def _make(sections: list[tuple[str, str, str]]) -> list[Chunk]:
    out: list[Chunk] = []
    seen: set[str] = set()
    for title, url, text in sections:
        text = _clean(text)
        if not text:
            continue
        cid = hashlib.sha1(f"{url}|{title}".encode()).hexdigest()[:12]
        while cid in seen:
            cid = hashlib.sha1(cid.encode()).hexdigest()[:12]
        seen.add(cid)
        out.append(Chunk(cid, title, url, text))
    return out


def _title(page: str, heading: str, level: int) -> str:
    return heading if level == 1 or not page else f"{page} › {heading}"


_HEADING = re.compile(r"^(#{1,3})\s+(.+?)\s*#*\s*$")


def chunk_markdown(md: str, url: str, page_title: str = "") -> list[Chunk]:
    sections: list[tuple[str, str, str]] = []
    page, title, link, buf, fence = page_title, page_title, url, [], False
    for line in md.splitlines():
        if line.strip().startswith("```"):
            fence = not fence
        m = None if fence else _HEADING.match(line)
        if not m:
            buf.append(line)
            continue
        sections.append((title, link, "\n".join(buf)))
        level, heading = len(m.group(1)), m.group(2).strip()
        if level == 1:
            page = heading
        title = _title(page, heading, level)
        link = url if level == 1 else f"{url}#{slugify(heading)}"
        buf = []
    sections.append((title, link, "\n".join(buf)))
    return _make(sections)


class _HtmlSections(HTMLParser):
    SKIP = {"script", "style", "nav", "footer", "header", "noscript", "svg", "form", "aside"}
    BLOCK = {"p", "li", "div", "br", "tr", "td", "th", "pre", "blockquote", "dd", "dt", "section", "table"}

    def __init__(self, url: str, only_main: bool):
        super().__init__(convert_charrefs=True)
        self.url, self.only_main = url, only_main
        self.depth_main = 0
        self.skip = 0
        self.in_title = False
        self.doc_title = ""
        self.page = ""
        self.heading: tuple[int, str | None] | None = None
        self.heading_text: list[str] = []
        self.sections: list[tuple[str, str, str]] = []
        self.cur_title, self.cur_url, self.buf = "", url, []

    def _capturing(self) -> bool:
        return self.skip == 0 and (not self.only_main or self.depth_main > 0)

    def handle_starttag(self, tag, attrs):
        if tag in ("main", "article"):
            self.depth_main += 1
        elif tag == "title":
            self.in_title = True
        elif tag in self.SKIP:
            self.skip += 1
        elif tag in ("h1", "h2", "h3") and self._capturing():
            self.heading = (int(tag[1]), dict(attrs).get("id"))
            self.heading_text = []
        elif tag in self.BLOCK:
            self.buf.append("\n")

    def handle_endtag(self, tag):
        if tag in ("main", "article"):
            self.depth_main = max(0, self.depth_main - 1)
        elif tag == "title":
            self.in_title = False
        elif tag in self.SKIP:
            self.skip = max(0, self.skip - 1)
        elif self.heading and tag == f"h{self.heading[0]}":
            level, hid = self.heading
            text = _clean(" ".join(self.heading_text)).replace("\n", " ")
            self.heading = None
            self.sections.append((self.cur_title, self.cur_url, "".join(self.buf)))
            if level == 1:
                self.page = text
            self.cur_title = _title(self.page, text, level)
            self.cur_url = f"{self.url}#{hid}" if hid and level > 1 else self.url
            self.buf = []
        elif tag in self.BLOCK:
            self.buf.append("\n")

    def handle_data(self, data):
        if self.in_title:
            self.doc_title += data
        elif self.heading is not None:
            self.heading_text.append(data)
        elif self._capturing():
            self.buf.append(data)

    def result(self) -> list[tuple[str, str, str]]:
        # Text before the first heading belongs to the page as a whole, not to its last section.
        first_title = self.doc_title.split("|")[0].strip() or self.page
        if self.sections and not self.sections[0][0]:
            self.sections[0] = (first_title, self.sections[0][1], self.sections[0][2])
        return [*self.sections, (self.cur_title or first_title, self.cur_url, "".join(self.buf))]


def chunk_html(html: str, url: str) -> list[Chunk]:
    only_main = bool(re.search(r"<(main|article)[\s>]", html, re.I))
    p = _HtmlSections(url, only_main)
    p.feed(html)
    p.close()
    return _make(p.result())


def load_folder(folder: str | Path, base_url: str = "") -> list[Chunk]:
    """Markdown and HTML files: docs/guide.md becomes <base_url>/guide, docs/faq.html stays <base_url>/faq.html."""
    root = Path(folder)
    chunks: list[Chunk] = []
    for path in sorted(root.rglob("*")):
        if path.suffix.lower() not in {".md", ".markdown", ".html", ".htm"}:
            continue
        is_md = path.suffix.lower() in {".md", ".markdown"}
        # HTML keeps its real file name; Markdown maps to the page a static-site generator would build from it.
        rel = (path.relative_to(root).with_suffix("") if is_md else path.relative_to(root)).as_posix()
        url = f"{base_url.rstrip('/')}/{rel}" if base_url else rel
        text = path.read_text(encoding="utf-8", errors="replace")
        chunks += chunk_markdown(text, url) if is_md else chunk_html(text, url)
    return chunks


def same_host_urls(sitemap_xml: str, sitemap_url: str, limit: int) -> list[str]:
    host = urlparse(sitemap_url).netloc
    root = ElementTree.fromstring(sitemap_xml)
    out: list[str] = []
    for el in root.iter():
        if not el.tag.endswith("loc") or not el.text:
            continue
        u = el.text.strip()
        p = urlparse(u)
        if p.scheme in ("http", "https") and p.netloc == host and u not in out:
            out.append(u)
        if len(out) >= limit:
            break
    return out


def crawl_sitemap(sitemap_url: str, fetch, limit: int = 200) -> list[Chunk]:
    """Fetch each same-host page in a sitemap. `fetch(url) -> str`; failed pages are skipped."""
    chunks: list[Chunk] = []
    for url in same_host_urls(fetch(sitemap_url), sitemap_url, limit):
        try:
            chunks += chunk_html(fetch(url), url)
        except Exception:  # noqa: BLE001 - one broken page shouldn't stop the crawl
            continue
    return chunks
