// @vitest-environment jsdom
import { describe, expect, it } from 'vitest';
import { mount } from '../src/ui';

describe('mount', () => {
  it('adds an accessible launcher inside a shadow root, closed by default', () => {
    const host = mount({ api: 'https://chat.example', title: 'Ask Brightdesk', accent: '#4fd1c5', greeting: 'Hi!' });
    const root = host.shadowRoot!;
    const btn = root.querySelector('button.launcher')!;
    const panel = root.querySelector('[role="dialog"]') as HTMLElement;
    expect(btn.getAttribute('aria-expanded')).toBe('false');
    expect(btn.getAttribute('aria-label')).toBe('Open Ask Brightdesk');
    expect(panel.hidden).toBe(true);
    expect(root.querySelector('[role="log"]')!.getAttribute('aria-live')).toBe('polite');
  });

  it('opens on click, shows the greeting, and closes on Escape', () => {
    const host = mount({ api: 'https://chat.example', title: 'Help', accent: '#4fd1c5', greeting: 'Hi there!' });
    const root = host.shadowRoot!;
    const btn = root.querySelector('button.launcher') as HTMLButtonElement;
    btn.click();
    const panel = root.querySelector('[role="dialog"]') as HTMLElement;
    expect(panel.hidden).toBe(false);
    expect(btn.getAttribute('aria-expanded')).toBe('true');
    // On phones the open panel is full-screen, so CSS hides the launcher via this class.
    expect(root.querySelector('.wrap')!.classList.contains('open')).toBe(true);
    expect(root.querySelector('[role="log"]')!.textContent).toContain('Hi there!');
    panel.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
    expect(panel.hidden).toBe(true);
    expect(root.querySelector('.wrap')!.classList.contains('open')).toBe(false);
  });

  it('renders answer text as text, never as HTML', () => {
    const host = mount({ api: 'x', title: 'Help', accent: '#000', greeting: '' });
    const root = host.shadowRoot!;
    const ui = (host as unknown as { __ui: { addBot: (t: string) => HTMLElement } }).__ui;
    const el = ui.addBot('<img src=x onerror=alert(1)>');
    expect(el.querySelector('img')).toBeNull();
    expect(el.textContent).toContain('<img');
    expect(root.querySelectorAll('img').length).toBe(0);
  });
});
