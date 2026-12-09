/** Only http(s) links are ever rendered. Anything else (javascript:, data:, junk) is dropped. */
export function safeUrl(url: string): string | null {
  try {
    const u = new URL(url);
    return u.protocol === 'http:' || u.protocol === 'https:' ? u.href : null;
  } catch {
    return null;
  }
}

/** Where the chat API lives: data-api if set, otherwise the server that served widget.js. */
export function apiBase(scriptSrc: string, dataApi: string | null): string {
  return new URL(dataApi || scriptSrc).origin;
}
