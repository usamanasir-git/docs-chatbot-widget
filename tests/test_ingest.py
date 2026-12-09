from chatbot.ingest import chunk_html, chunk_markdown, same_host_urls

MD = """# Billing

Intro about billing.

## Change your plan

Go to Settings > Plan and pick a new plan. Changes apply right away.

## Refunds

We refund within 14 days of purchase.
"""


def test_markdown_splits_by_heading_with_anchors():
    chunks = chunk_markdown(MD, url="https://help.example/billing")
    assert [c.title for c in chunks] == ["Billing", "Billing › Change your plan", "Billing › Refunds"]
    assert chunks[1].url == "https://help.example/billing#change-your-plan"
    assert "Settings > Plan" in chunks[1].text


def test_markdown_drops_empty_sections():
    chunks = chunk_markdown("# Title\n\n## Empty\n\n## Real\n\nText here.\n", url="u")
    assert [c.title for c in chunks] == ["Title › Real"]


HTML = """<html><head><title>Getting started | Brightdesk</title><script>var x=1</script></head>
<body><nav>Home Pricing Login</nav><main>
<h1>Getting started</h1><p>Create a workspace in two minutes.</p>
<h2 id="invite">Invite your team</h2><p>Open <b>Team</b> and send invites.</p>
</main><footer>© Brightdesk</footer></body></html>"""


def test_html_uses_main_content_and_heading_ids():
    chunks = chunk_html(HTML, url="https://help.example/start")
    assert [c.title for c in chunks] == ["Getting started", "Getting started › Invite your team"]
    assert chunks[1].url == "https://help.example/start#invite"
    text = " ".join(c.text for c in chunks)
    assert "Open Team and send invites." in text
    assert "Pricing Login" not in text and "var x" not in text and "©" not in text


def test_chunk_ids_are_unique_and_stable():
    a = chunk_markdown(MD, url="https://help.example/billing")
    b = chunk_markdown(MD, url="https://help.example/billing")
    assert [c.id for c in a] == [c.id for c in b]
    assert len({c.id for c in a}) == len(a)


SITEMAP = """<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
<url><loc>https://help.example/a</loc></url><url><loc>https://evil.example/x</loc></url>
<url><loc>https://help.example/b</loc></url></urlset>"""


def test_sitemap_keeps_same_host_only_and_respects_limit():
    assert same_host_urls(SITEMAP, "https://help.example/sitemap.xml", limit=10) == [
        "https://help.example/a", "https://help.example/b"]
    assert same_host_urls(SITEMAP, "https://help.example/sitemap.xml", limit=1) == ["https://help.example/a"]


def test_crawl_fetches_same_host_pages_and_skips_failures():
    from chatbot.ingest import crawl_sitemap

    pages = {
        "https://help.example/sitemap.xml": SITEMAP,
        "https://help.example/a": "<main><h1>A</h1><p>Alpha text.</p></main>",
    }  # /b is missing: a fetch error must not stop the crawl

    def fetch(url):
        if url not in pages:
            raise OSError("404")
        return pages[url]

    chunks = crawl_sitemap("https://help.example/sitemap.xml", fetch=fetch, limit=10)
    assert [(c.title, c.url) for c in chunks] == [("A", "https://help.example/a")]


def test_text_before_first_heading_takes_the_page_title():
    html = ("<html><head><title>Billing | Help</title></head><body><main><p>Banner text.</p>"
            "<h1>Billing</h1><p>Intro.</p><h2 id='refunds'>Refunds</h2><p>Within 14 days.</p></main></body></html>")
    chunks = chunk_html(html, url="https://h.example/billing.html")
    assert [(c.title, c.url) for c in chunks] == [
        ("Billing", "https://h.example/billing.html"),
        ("Billing", "https://h.example/billing.html"),
        ("Billing › Refunds", "https://h.example/billing.html#refunds"),
    ]


def test_folder_urls_point_at_files_that_exist(tmp_path):
    from chatbot.ingest import load_folder

    (tmp_path / "billing.html").write_text("<main><h1>Billing</h1><p>x</p></main>", encoding="utf-8")
    (tmp_path / "guide.md").write_text("# Guide\n\ny\n", encoding="utf-8")
    urls = sorted(c.url for c in load_folder(tmp_path, "https://h.example/docs/"))
    # HTML keeps its real file name; Markdown maps to the page a static-site generator would build.
    assert urls == ["https://h.example/docs/billing.html", "https://h.example/docs/guide"]
