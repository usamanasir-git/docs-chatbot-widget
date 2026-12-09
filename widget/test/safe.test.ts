import { describe, expect, it } from 'vitest';
import { apiBase, safeUrl } from '../src/safe';

describe('safeUrl', () => {
  it('allows http and https only', () => {
    expect(safeUrl('https://help.example/a#b')).toBe('https://help.example/a#b');
    expect(safeUrl('http://help.example/')).toBe('http://help.example/');
    expect(safeUrl('javascript:alert(1)')).toBeNull();
    expect(safeUrl('data:text/html,hi')).toBeNull();
    expect(safeUrl('not a url')).toBeNull();
  });
});

describe('apiBase', () => {
  it('uses data-api when given, else the script origin', () => {
    expect(apiBase('https://chat.example/widget.js', null)).toBe('https://chat.example');
    expect(apiBase('https://chat.example/widget.js', 'https://api.example/')).toBe('https://api.example');
  });
});
