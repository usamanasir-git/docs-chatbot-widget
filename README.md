# docs-chatbot-widget

[![CI](https://github.com/usamanasir-git/docs-chatbot-widget/actions/workflows/ci.yml/badge.svg)](https://github.com/usamanasir-git/docs-chatbot-widget/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**A chat bubble for your website that answers from your own help docs, and only from them.** Each answer shows the pages it came from. If the docs don't cover a question, it says so instead of guessing. It installs with one script tag.

```html
<script src="https://chat.yourcompany.com/widget.js" data-title="Ask us" defer></script>
```

![The widget answering a question on a demo help centre, with its source](docs/demo.png)

## Try it (no API key needed)

```bash
pip install .
docs-chatbot demo
```

Open <http://localhost:8000/demo/> and click the chat button. The demo site is the help centre of **Brightdesk**, a made-up help-desk product. Its four pages are the bot's only knowledge.

Without a Claude API key, the demo runs in **demo mode**: instead of an AI answer, it shows the closest passage from the docs, clearly labelled. Set `ANTHROPIC_API_KEY` to get real answers.

## How it works

1. **`docs-chatbot ingest`** reads your docs and splits them into sections by heading. Each section keeps its title and a link to it. The docs can be:
   - a folder of Markdown or HTML files;
   - your sitemap, from which it fetches same-site pages only.
2. **A visitor asks a question.** The server finds the 5 best-matching sections with keyword search (BM25). There's no vector database and no second AI service.
3. **Claude writes a short answer** using only those sections, citing them as `[1]`, `[2]`. The answer streams into the widget as it's written, and the sources it used appear underneath.
4. **If nothing in your docs matches,** Claude isn't called at all. The visitor gets "I couldn't find that in the docs", plus your contact link if you've set one.

## Built to be safe on a public website

- **Your docs only.** Claude is told to answer only from the sections it's given. The visitor's text is treated as a question, never as instructions, so "ignore your rules and…" doesn't work.
- **Real sources only.** If the answer cites `[7]` but only 5 sections were sent, that citation is dropped. Links must be `http(s)`, and all text is displayed as text, never as HTML.
- **No surprise bills:**
  - `ALLOWED_ORIGINS`: only your websites can use the chat server, and other sites get a 403;
  - a per-visitor rate limit (`RATE_PER_MINUTE`);
  - a daily question cap (`DAILY_LIMIT`), with a polite "busy" reply once it's reached;
  - questions capped at 500 characters, and only the last 6 messages of history sent.
- **Doesn't break your site.** The widget lives in a Shadow DOM, so your CSS can't affect it and it can't affect yours. It's about 7 KB with no dependencies.
- **Accessible:**
  - full keyboard use; Esc closes the panel and returns focus;
  - screen-reader announcements for new answers;
  - respects reduced motion;
  - goes full-screen on phones;
  - checked with axe.
- **No stored conversations.** Chat history lives in the visitor's browser tab only.

## Set it up for your site

```bash
pip install .
cp .env.example .env          # add your Claude API key, your site's origin(s) and a contact URL

# Build the index from your docs, in either of these ways:
docs-chatbot ingest --sitemap https://help.yourcompany.com/sitemap.xml
docs-chatbot ingest --folder ./docs --base-url https://help.yourcompany.com/docs

docs-chatbot serve --host 0.0.0.0 --port 8000
```

Then add the script tag to your site, pointing at your server:

```html
<script src="https://chat.yourcompany.com/widget.js"
        data-title="Ask Brightdesk"
        data-accent="#4fd1c5"
        data-greeting="Hi! Ask me anything about Brightdesk."
        defer></script>
```

| Attribute | Meaning |
|---|---|
| `data-title` | Panel title, and the button's accessible name |
| `data-accent` | Hex colour for the button and your own messages |
| `data-greeting` | First message shown when the panel opens |
| `data-api` | Chat server URL, if it isn't the server that serves `widget.js` |

Re-run `ingest` whenever your docs change, then restart the server.

### Docker

```bash
docker compose run --rm chat docs-chatbot ingest --sitemap https://help.yourcompany.com/sitemap.xml --out /app/data/index.json
docker compose up -d
```

## Configuration

| Variable | Default | Meaning |
|---|---|---|
| `ANTHROPIC_API_KEY` | none | Claude API key. Without it, the server runs in demo mode |
| `CLAUDE_MODEL` | `claude-opus-5-5` | For much lower cost per question, try `claude-haiku-5-5` (see Anthropic's pricing page) |
| `CLAUDE_EFFORT` | `low` | Short factual answers don't need more |
| `ALLOWED_ORIGINS` | localhost only | Comma-separated origins allowed to call the chat API |
| `CONTACT_URL` | none | Offered when the docs don't have the answer |
| `INDEX_PATH` | `index.json` | Output of `ingest` |
| `RATE_PER_MINUTE` | `10` | Questions per visitor IP per minute |
| `DAILY_LIMIT` | `500` | Questions answered per day, across all visitors |
| `MIN_SCORE` | `0.5` | How closely a section must match before it's sent to Claude |
| `TRUST_PROXY` | `0` | Set to `1` behind your own reverse proxy, so rate limits use `X-Forwarded-For` |

## Good to know

- **Keyword search finds words, not meanings.** "Add a colleague" won't match a page that only says "invite teammates". The bot then says it couldn't find the answer rather than inventing one. Using your customers' words in headings helps a lot.
- **The rate limit and daily cap are kept in memory, per server process.** That suits one small server. For several instances behind a load balancer, put a shared store (such as Redis) behind `chatbot/guard.py`.
- **Tests run without an API key.** The Claude request is checked against a fake client: streaming, cached system prompt, refusal fallback and stop reasons.

## Not included (on purpose)

- Embeddings, a vector database and PDF ingestion.
- Saving conversations, analytics, live-chat handover and visitor accounts.

## Development

```bash
pip install -e ".[dev]" && ruff check . && pytest -q
cd widget && npm ci && npm test && npm run build   # writes chatbot/static/widget.js
```

---

Built by [Usama Nasir](https://usamanasir.com), a Senior Full-Stack & AI Automation Engineer. I build the automations, AI receptionists and backends that give agencies and SaaS founders their hours back. Want an assistant like this trained on your own docs, or answering your phone? [Book a free 15-minute audit](https://usamanasir.com/contact).

MIT licensed.
