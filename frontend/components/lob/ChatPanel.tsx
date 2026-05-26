'use client';

import { useState } from 'react';
import { Modal } from '@/components/ui/Modal';
import { Button } from '@/components/ui/Button';
import type { PersonaKey } from '@/lib/types';

export interface ChatPanelProps {
  personaKey: PersonaKey;
}

/**
 * Right-rail chat on desktop (lg+); on mobile/tablet, a floating action button
 * opens a full-screen modal (bottom-sheet on small screens via <Modal>).
 */
export function ChatPanel({ personaKey }: ChatPanelProps) {
  const [open, setOpen] = useState(false);

  const content = (
    <div className="flex h-full flex-col">
      <div className="border-b border-slate-200 px-4 py-3">
        <h2 className="text-base font-semibold text-slate-900">AI Assistant</h2>
        <p className="text-xs text-slate-500">Context: {personaKey}</p>
      </div>
      <div className="flex-1 overflow-y-auto p-4 space-y-3 text-sm text-slate-700">
        <p className="rounded-md bg-slate-100 p-3">
          Hi! Ask me anything about this claim — I'll cite the relevant policy sections.
        </p>
      </div>
      <form className="border-t border-slate-200 p-3 flex gap-2">
        <input
          type="text"
          placeholder="Ask a question..."
          className="
            flex-1 min-h-tap rounded-md border border-slate-300 px-3
            focus:outline-none focus:ring-2 focus:ring-brand-500
          "
        />
        <Button type="submit" size="md">
          Send
        </Button>
      </form>
    </div>
  );

  return (
    <>
      {/* Desktop: right-rail panel */}
      <div className="hidden lg:flex h-full flex-col">{content}</div>

      {/* Mobile/tablet: floating action button */}
      <button
        type="button"
        onClick={() => setOpen(true)}
        aria-label="Open AI assistant"
        className="
          lg:hidden
          fixed bottom-20 right-4 z-30
          inline-flex items-center justify-center
          h-14 w-14 rounded-full
          bg-brand-600 text-white shadow-lg
          hover:bg-brand-700
          focus:outline-none focus:ring-2 focus:ring-brand-500
        "
      >
        <svg
          xmlns="http://www.w3.org/2000/svg"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          className="h-6 w-6"
          aria-hidden="true"
        >
          <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
        </svg>
      </button>

      <Modal open={open} onClose={() => setOpen(false)} title="AI Assistant">
        <div className="h-[70vh]">{content}</div>
      </Modal>
    </>
  );
}
