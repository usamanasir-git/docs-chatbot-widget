// Incremental Server-Sent Events parser for fetch() streams (EventSource can't POST).
export interface SseEvent {
  event: string;
  data: any;
}

export class SseParser {
  private buf = '';

  push(chunk: string): SseEvent[] {
    this.buf += chunk.replace(/\r\n/g, '\n');
    const out: SseEvent[] = [];
    let end: number;
    while ((end = this.buf.indexOf('\n\n')) !== -1) {
      const block = this.buf.slice(0, end);
      this.buf = this.buf.slice(end + 2);
      let event = 'message';
      const data: string[] = [];
      for (const line of block.split('\n')) {
        if (line.startsWith('event:')) event = line.slice(6).trim();
        else if (line.startsWith('data:')) data.push(line.slice(5).trimStart());
      }
      try {
        out.push({ event, data: JSON.parse(data.join('\n') || '{}') });
      } catch {
        // Ignore a malformed event rather than breaking the whole answer.
      }
    }
    return out;
  }
}
