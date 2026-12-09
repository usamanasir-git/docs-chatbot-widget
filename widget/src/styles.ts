export const css = (accent: string) => `
:host { all: initial; }
* { box-sizing: border-box; }
.wrap { position: fixed; right: 20px; bottom: 20px; z-index: 2147483000;
  font: 15px/1.5 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; color: #e9edf3; --accent: ${accent}; }
.launcher { width: 56px; height: 56px; border-radius: 50%; border: 0; cursor: pointer; background: var(--accent);
  color: #0b0e14; display: grid; place-items: center; box-shadow: 0 8px 24px rgba(0,0,0,.35);
  transition: transform .15s ease; }
.launcher:hover { transform: scale(1.05); }
.launcher:focus-visible, button:focus-visible, textarea:focus-visible, a:focus-visible {
  outline: 3px solid var(--accent); outline-offset: 2px; }
.panel { position: absolute; right: 0; bottom: 72px; width: 370px; height: min(560px, calc(100vh - 120px));
  display: flex; flex-direction: column; background: #12161f; border: 1px solid #262d3b; border-radius: 16px;
  overflow: hidden; box-shadow: 0 20px 60px rgba(0,0,0,.45); }
.panel[hidden] { display: none; }
.head { display: flex; align-items: center; justify-content: space-between; padding: 12px 14px;
  border-bottom: 1px solid #262d3b; font-weight: 600; }
.head button { background: none; border: 0; color: #9aa3b5; cursor: pointer; font-size: 20px; line-height: 1;
  padding: 4px 8px; border-radius: 6px; }
.log { flex: 1; overflow-y: auto; padding: 14px; display: flex; flex-direction: column; gap: 10px; }
.msg { max-width: 88%; padding: 9px 12px; border-radius: 12px; white-space: pre-wrap; word-wrap: break-word; }
.bot { background: #1b2130; align-self: flex-start; border-bottom-left-radius: 4px; }
.user { background: var(--accent); color: #0b0e14; align-self: flex-end; border-bottom-right-radius: 4px; }
.sources { margin-top: 8px; padding-top: 8px; border-top: 1px solid #2b3345; font-size: 13px; }
.sources p { margin: 0 0 4px; color: #9aa3b5; }
.sources a { color: var(--accent); display: block; text-decoration: underline; text-underline-offset: 2px; }
.typing { color: #9aa3b5; }
form { display: flex; gap: 8px; padding: 10px; border-top: 1px solid #262d3b; }
textarea { flex: 1; resize: none; height: 44px; max-height: 120px; padding: 10px; border-radius: 10px; overflow-y: auto;
  border: 1px solid #2b3345; background: #0d1118; color: inherit; font: inherit; line-height: 1.4; }
form button { border: 0; border-radius: 10px; padding: 0 14px; background: var(--accent); color: #0b0e14;
  font-weight: 600; cursor: pointer; font: inherit; }
form button:disabled { opacity: .5; cursor: default; }
.note { padding: 0 12px 10px; font-size: 12px; color: #7d8699; }
.sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
@media (max-width: 480px) {
  .wrap { right: 12px; bottom: 12px; }
  .panel { position: fixed; inset: 0; width: auto; height: auto; border-radius: 0; }
  .wrap.open .launcher { display: none; } /* the panel's × closes it */
}
@media (prefers-reduced-motion: reduce) { .launcher { transition: none; } .launcher:hover { transform: none; } }
`;
