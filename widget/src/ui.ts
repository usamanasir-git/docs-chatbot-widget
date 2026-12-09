import { safeUrl } from './safe';
import { SseParser } from './sse';
import { css } from './styles';

export interface Options {
  api: string;
  title: string;
  accent: string;
  greeting: string;
}

interface Source {
  n: number;
  title: string;
  url: string;
}

const ICON = '<svg width="26" height="26" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M4 5h16v11H8l-4 4V5z" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>';

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls?: string, text?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text; // always text, never HTML
  return e;
}

export function mount(opts: Options): HTMLElement {
  const host = document.createElement('div');
  host.setAttribute('data-docs-chatbot', '');
  const root = host.attachShadow({ mode: 'open' });
  const style = el('style');
  style.textContent = css(opts.accent);

  const wrap = el('div', 'wrap');
  const launcher = el('button', 'launcher');
  launcher.type = 'button';
  launcher.innerHTML = ICON; // static, trusted markup
  launcher.setAttribute('aria-label', `Open ${opts.title}`);
  launcher.setAttribute('aria-expanded', 'false');
  launcher.setAttribute('aria-controls', 'dcw-panel');

  const panel = el('div', 'panel');
  panel.id = 'dcw-panel';
  panel.hidden = true;
  panel.setAttribute('role', 'dialog');
  panel.setAttribute('aria-label', opts.title);

  const header = el('div', 'head'); // not <header>: that would add a second 'banner' landmark to the host page
  const close = el('button', undefined, '×');
  close.type = 'button';
  close.setAttribute('aria-label', 'Close chat');
  header.append(el('span', undefined, opts.title), close);

  const log = el('div', 'log');
  log.setAttribute('role', 'log');
  log.setAttribute('aria-live', 'polite');

  const form = el('form');
  const label = el('label', 'sr', 'Your question');
  label.htmlFor = 'dcw-q';
  const input = el('textarea');
  input.id = 'dcw-q';
  input.maxLength = 500;
  input.placeholder = 'Ask a question…';
  const send = el('button', undefined, 'Send');
  send.type = 'submit';
  form.append(label, input, send);

  panel.append(header, log, form, el('p', 'note', 'Answers come from our help docs and may be incomplete.'));
  wrap.append(panel, launcher);
  root.append(style, wrap);
  document.body.appendChild(host);

  const history: { role: 'user' | 'assistant'; content: string }[] = [];
  let greeted = false;
  let busy = false;

  function scroll() {
    log.scrollTop = log.scrollHeight;
  }
  function addUser(text: string) {
    log.append(el('div', 'msg user', text));
    scroll();
  }
  function addBot(text: string): HTMLElement {
    const m = el('div', 'msg bot', text);
    log.append(m);
    scroll();
    return m;
  }
  function addSources(msg: HTMLElement, sources: Source[]) {
    const links = sources.map((s) => ({ ...s, href: safeUrl(s.url) })).filter((s) => s.href);
    if (!links.length) return;
    const box = el('div', 'sources');
    box.append(el('p', undefined, 'Sources'));
    for (const s of links) {
      const a = el('a', undefined, `[${s.n}] ${s.title}`);
      a.href = s.href!;
      a.target = '_blank';
      a.rel = 'noopener noreferrer';
      box.append(a);
    }
    msg.append(box);
    scroll();
  }

  function open() {
    wrap.classList.add('open');
    panel.hidden = false;
    launcher.setAttribute('aria-expanded', 'true');
    launcher.setAttribute('aria-label', `Close ${opts.title}`);
    if (!greeted && opts.greeting) {
      addBot(opts.greeting);
      greeted = true;
    }
    input.focus();
  }
  function hide() {
    wrap.classList.remove('open');
    panel.hidden = true;
    launcher.setAttribute('aria-expanded', 'false');
    launcher.setAttribute('aria-label', `Open ${opts.title}`);
    launcher.focus();
  }

  launcher.addEventListener('click', () => (panel.hidden ? open() : hide()));
  close.addEventListener('click', hide);
  panel.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') hide();
  });
  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      form.requestSubmit();
    }
  });

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const question = input.value.trim();
    if (!question || busy) return;
    busy = true;
    send.disabled = true;
    input.value = '';
    addUser(question);
    const msg = addBot('');
    msg.classList.add('typing');
    msg.textContent = '…';
    let answer = '';
    try {
      const res = await fetch(`${opts.api}/api/chat`, {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ question, history: history.slice(-6) }),
      });
      if (!res.ok || !res.body) {
        msg.textContent = res.status === 429 ? 'Too many questions at once. Please wait a minute.' : 'Sorry, the chat is unavailable right now.';
        return;
      }
      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      const parser = new SseParser();
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        for (const ev of parser.push(decoder.decode(value, { stream: true }))) {
          if (ev.event === 'delta') {
            if (!answer) msg.classList.remove('typing');
            answer += ev.data.text;
            msg.textContent = answer;
            scroll();
          } else if (ev.event === 'replace') {
            answer = ev.data.text;
            msg.textContent = answer;
          } else if (ev.event === 'sources') {
            addSources(msg, ev.data.sources || []);
          }
        }
      }
      history.push({ role: 'user', content: question }, { role: 'assistant', content: answer });
    } catch {
      msg.textContent = 'Sorry, the connection dropped. Please try again.';
    } finally {
      msg.classList.remove('typing');
      busy = false;
      send.disabled = false;
      input.focus();
    }
  });

  // Internal hook for tests.
  (host as unknown as { __ui: unknown }).__ui = { addBot, addSources };
  return host;
}
