export interface ChatStreamRequest { claimId?: string; persona?: string; message: string; signal?: AbortSignal; }
export interface Citation { id: string; label: string; url?: string; }
export interface ChatToken { token: string; done?: boolean; citations?: Citation[]; }
export type TokenHandler = (token: ChatToken) => void;

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? '/api';
function endpoint(path: string): string { return path.startsWith('http') ? path : `${API_BASE}${path}`; }

function normalizePayload(req: ChatStreamRequest) {
  return { resource: 'claims', tool: 'chat', arguments: { claim_id: req.claimId, persona: req.persona, message: req.message } };
}

function parseJsonToken(value: unknown): ChatToken {
  if (typeof value === 'string') return { token: value };
  const obj = value as { token?: unknown; content?: unknown; text?: unknown; done?: unknown; citations?: unknown };
  const token = typeof obj.token === 'string' ? obj.token : typeof obj.content === 'string' ? obj.content : typeof obj.text === 'string' ? obj.text : '';
  return { token, done: obj.done === true, citations: Array.isArray(obj.citations) ? obj.citations as Citation[] : undefined };
}

export async function streamMcpChat(req: ChatStreamRequest, onToken: TokenHandler): Promise<{ content: string; citations: Citation[] }> {
  const res = await fetch(endpoint('/mcp/call'), { method: 'POST', headers: { Accept: 'text/event-stream, application/json', 'Content-Type': 'application/json' }, body: JSON.stringify(normalizePayload(req)), signal: req.signal, credentials: 'include' });
  if (!res.ok) throw new Error(`MCP chat failed: ${res.status}`);
  const contentType = res.headers?.get?.('content-type') ?? '';
  let content = '';
  let citations: Citation[] = [];
  const append = (part: ChatToken) => { content += part.token; if (part.citations?.length) citations = part.citations; onToken(part); };
  if (res.body && contentType.includes('text/event-stream')) {
    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const frames = buffer.split('\n\n');
      buffer = frames.pop() ?? '';
      for (const frame of frames) {
        const line = frame.split('\n').find((entry) => entry.startsWith('data:'));
        if (!line) continue;
        const data = line.slice(5).trim();
        if (data === '[DONE]') { append({ token: '', done: true }); continue; }
        try { append(parseJsonToken(JSON.parse(data) as unknown)); } catch { append({ token: data }); }
      }
    }
  } else {
    let text = '';
    if (res.body) {
      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      while (true) { const { done, value } = await reader.read(); if (done) break; text += decoder.decode(value, { stream: true }); }
    } else {
      text = await res.text();
    }
    try {
      const parsed = JSON.parse(text) as { content?: string; response?: string; citations?: Citation[]; chunks?: unknown[] };
      if (parsed.chunks) parsed.chunks.map(parseJsonToken).forEach(append); else append({ token: parsed.content ?? parsed.response ?? text, citations: parsed.citations });
    } catch { append({ token: text }); }
  }
  return { content, citations };
}
