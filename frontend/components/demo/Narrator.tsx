'use client';

import { useEffect, useState } from 'react';
import { Button } from '@/components/ui/Button';

export function Narrator({ title, text }: { title: string; text: string }) {
  const [voice, setVoice] = useState(false);

  useEffect(() => {
    if (!voice || typeof window === 'undefined' || !('speechSynthesis' in window)) return;
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(`${title}. ${text}`);
    utterance.rate = 0.95;
    window.speechSynthesis.speak(utterance);
    return () => window.speechSynthesis.cancel();
  }, [text, title, voice]);

  return (
    <aside className="rounded-2xl border border-brand-200 bg-brand-50 p-4 text-brand-950 shadow-sm dark:border-brand-800 dark:bg-brand-950 dark:text-brand-50" aria-live="polite">
      <div className="flex items-start gap-3">
        <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-brand-600 text-white">🎙️</div>
        <div className="min-w-0 flex-1">
          <h2 className="text-lg font-semibold">{title}</h2>
          <p className="mt-1 text-sm leading-6">{text}</p>
        </div>
        <Button size="sm" variant="secondary" onClick={() => setVoice((v) => !v)} aria-pressed={voice}>{voice ? 'Voice on' : 'Voice off'}</Button>
      </div>
    </aside>
  );
}
