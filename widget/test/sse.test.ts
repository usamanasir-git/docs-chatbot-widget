import { describe, expect, it } from 'vitest';
import { SseParser } from '../src/sse';

describe('SseParser', () => {
  it('parses complete events', () => {
    const p = new SseParser();
    expect(p.push('event: delta\ndata: {"text":"Hi"}\n\n')).toEqual([{ event: 'delta', data: { text: 'Hi' } }]);
  });

  it('handles events split across network chunks', () => {
    const p = new SseParser();
    expect(p.push('event: del')).toEqual([]);
    expect(p.push('ta\ndata: {"text":"a"}\n')).toEqual([]);
    expect(p.push('\nevent: done\ndata: {}\n\n')).toEqual([
      { event: 'delta', data: { text: 'a' } },
      { event: 'done', data: {} },
    ]);
  });

  it('accepts CRLF line endings', () => {
    const p = new SseParser();
    expect(p.push('event: done\r\ndata: {}\r\n\r\n')).toEqual([{ event: 'done', data: {} }]);
  });

  it('skips malformed data instead of throwing', () => {
    const p = new SseParser();
    expect(p.push('event: delta\ndata: {oops\n\n')).toEqual([]);
  });
});
