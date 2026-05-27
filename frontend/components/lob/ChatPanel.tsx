'use client';
import { useState } from 'react';
import { Modal } from '@/components/ui/Modal';
import { ChatStream } from '@/components/chat/ChatStream';
export interface ChatPanelProps { personaKey: string; claimId?: string; }
export function ChatPanel({ personaKey, claimId }: ChatPanelProps) {
  const [open, setOpen] = useState(false);
  const content = <ChatStream personaKey={personaKey} claimId={claimId} />;
  return <><div className="hidden h-full flex-col lg:flex">{content}</div><button type="button" onClick={() => setOpen(true)} aria-label="Open AI assistant" className="fixed bottom-20 right-4 z-30 inline-flex h-14 w-14 items-center justify-center rounded-full bg-brand-600 text-white shadow-lg hover:bg-brand-700 focus:outline-none focus:ring-2 focus:ring-brand-500 lg:hidden">💬</button><Modal open={open} onClose={() => setOpen(false)} title="AI Assistant"><div className="h-[70vh]">{content}</div></Modal></>;
}
