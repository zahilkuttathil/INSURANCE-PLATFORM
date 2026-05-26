'use client';
import { FormEvent, useState } from 'react';
import { Modal } from '@/components/ui/Modal';
import { Button } from '@/components/ui/Button';
import { useChat } from '@/lib/query/hooks';

export interface ChatPanelProps { personaKey: string; claimId?: string; }
interface Message { role: 'user' | 'assistant'; content: string; }
export function ChatPanel({ personaKey, claimId }: ChatPanelProps) {
  const [open, setOpen] = useState(false); const [input, setInput] = useState(''); const [messages, setMessages] = useState<Message[]>([{ role: 'assistant', content: "Hi! Ask me anything about this claim — I'll cite policy and rule context." }]); const chat = useChat();
  const submit = (event: FormEvent) => { event.preventDefault(); const message = input.trim(); if (!message) return; setMessages((m) => [...m, { role: 'user', content: message }]); setInput(''); chat.mutate({ claim_id: claimId, persona: personaKey, message }, { onSuccess: (res) => setMessages((m) => [...m, { role: 'assistant', content: res.content }]) }); };
  const content = <div className="flex h-full flex-col"><div className="border-b border-slate-200 px-4 py-3"><h2 className="text-base font-semibold text-slate-900">AI Assistant</h2><p className="text-xs text-slate-500">Context: {personaKey}</p></div><div aria-live="polite" className="flex-1 space-y-3 overflow-y-auto p-4 text-sm text-slate-700">{messages.map((m, i) => <p key={`${m.role}-${i}`} className={`rounded-md p-3 ${m.role === 'assistant' ? 'bg-slate-100' : 'bg-brand-50 text-brand-900'}`}>{chat.isPending && i === messages.length - 1 && m.role === 'user' ? `${m.content}` : m.content}</p>)}{chat.isPending && <p className="rounded-md bg-slate-100 p-3">Streaming response…</p>}</div><form onSubmit={submit} className="flex gap-2 border-t border-slate-200 p-3"><input type="text" value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ask a question..." className="min-h-tap flex-1 rounded-md border border-slate-300 px-3 focus:outline-none focus:ring-2 focus:ring-brand-500" /><Button type="submit" size="md">Send</Button></form></div>;
  return <><div className="hidden h-full flex-col lg:flex">{content}</div><button type="button" onClick={() => setOpen(true)} aria-label="Open AI assistant" className="fixed bottom-20 right-4 z-30 inline-flex h-14 w-14 items-center justify-center rounded-full bg-brand-600 text-white shadow-lg hover:bg-brand-700 focus:outline-none focus:ring-2 focus:ring-brand-500 lg:hidden">💬</button><Modal open={open} onClose={() => setOpen(false)} title="AI Assistant"><div className="h-[70vh]">{content}</div></Modal></>;
}
