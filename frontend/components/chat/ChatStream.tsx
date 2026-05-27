'use client';
import { FormEvent, useState } from 'react';
import { streamMcpChat, type Citation } from '@/lib/chat/mcpClient';
import { Button } from '@/components/ui/Button';
import { MicButton } from '@/components/voice/MicButton';
import { TranscriptBubble } from '@/components/voice/TranscriptBubble';

interface Message { id: string; role: 'user' | 'assistant'; content: string; citations?: Citation[]; }
export function ChatStream({ personaKey, claimId }: { personaKey: string; claimId?: string }) {
  const [messages, setMessages] = useState<Message[]>([{ id: 'intro', role: 'assistant', content: "Hi! Ask me anything about this claim — I'll cite policy and rule context." }]);
  const [input, setInput] = useState('');
  const [streaming, setStreaming] = useState(false);
  const [partialTranscript, setPartialTranscript] = useState('');
  const submit = async (event?: FormEvent) => {
    event?.preventDefault();
    const message = input.trim();
    if (!message || streaming) return;
    const assistantId = `a-${Date.now()}`;
    setMessages((prev) => [...prev, { id: `u-${Date.now()}`, role: 'user', content: message }, { id: assistantId, role: 'assistant', content: '' }]);
    setInput(''); setStreaming(true);
    try {
      const result = await streamMcpChat({ claimId, persona: personaKey, message }, (part) => setMessages((prev) => prev.map((m) => m.id === assistantId ? { ...m, content: m.content + part.token, citations: part.citations ?? m.citations } : m)));
      setMessages((prev) => prev.map((m) => m.id === assistantId ? { ...m, content: result.content || m.content, citations: result.citations } : m));
    } catch { setMessages((prev) => prev.map((m) => m.id === assistantId ? { ...m, content: 'Unable to reach the MCP chat tool. Please try again.' } : m)); }
    finally { setStreaming(false); }
  };
  return <div className="flex h-full flex-col"><div className="border-b border-slate-200 px-4 py-3"><h2 className="text-base font-semibold text-slate-900">AI Assistant</h2><p className="text-xs text-slate-500">MCP claims.chat • {personaKey}</p></div><div aria-live="polite" className="flex-1 space-y-3 overflow-y-auto p-4 text-sm text-slate-700">{messages.map((m) => <article key={m.id} className={m.role === 'assistant' ? 'rounded-md bg-slate-100 p-3' : 'rounded-md bg-brand-50 p-3 text-brand-900'}><p className="whitespace-pre-wrap">{m.content || (streaming && m.role === 'assistant' ? 'Streaming…' : '')}</p>{m.role === 'assistant' && m.content && <button type="button" className="mt-2 text-xs font-medium text-brand-700 underline" onClick={() => navigator.clipboard?.writeText(m.content)}>Copy</button>}{m.citations?.length ? <div className="mt-2 flex flex-wrap gap-2">{m.citations.map((c) => <a key={c.id} href={c.url ?? '#'} className="rounded-full bg-white px-2 py-1 text-xs text-brand-700 ring-1 ring-brand-200">{c.label}</a>)}</div> : null}</article>)}{partialTranscript && <TranscriptBubble text={partialTranscript} final={false} />}</div><form onSubmit={(e) => void submit(e)} className="flex items-center gap-2 border-t border-slate-200 p-3"><MicButton onTranscript={(t) => { setPartialTranscript(t.text); if (t.final) { setInput(t.text); setPartialTranscript(''); } }} /><input type="text" value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ask a question..." className="min-h-tap flex-1 rounded-md border border-slate-300 px-3 focus:outline-none focus:ring-2 focus:ring-brand-500" /><Button type="submit" size="md" disabled={streaming}>Send</Button></form></div>;
}
