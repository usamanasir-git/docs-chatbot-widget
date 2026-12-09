// <script src="https://your-chat-server/widget.js" data-title="Ask us" data-accent="#4fd1c5" defer></script>
import { apiBase } from './safe';
import { mount } from './ui';

(() => {
  const script = document.currentScript as HTMLScriptElement | null;
  if (!script || document.querySelector('[data-docs-chatbot]')) return;
  const d = script.dataset;
  const start = () =>
    mount({
      api: apiBase(script.src, d.api ?? null),
      title: d.title || 'Ask our docs',
      accent: /^#[0-9a-f]{3,8}$/i.test(d.accent || '') ? d.accent! : '#4fd1c5',
      greeting: d.greeting ?? 'Hi! Ask me anything about our product. I answer from the help docs.',
    });
  if (document.body) start();
  else document.addEventListener('DOMContentLoaded', start);
})();
