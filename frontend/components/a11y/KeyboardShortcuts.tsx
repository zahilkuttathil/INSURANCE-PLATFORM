'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Modal } from '@/components/ui/Modal';
import { Button } from '@/components/ui/Button';

export function KeyboardShortcuts() {
  const router = useRouter();
  const [open, setOpen] = useState(false);
  const [leader, setLeader] = useState(false);

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement | null;
      const editing = target?.tagName === 'INPUT' || target?.tagName === 'TEXTAREA' || target?.isContentEditable;
      if (editing) return;
      if (event.key === '?') { event.preventDefault(); setOpen(true); return; }
      if (event.key === '/') { event.preventDefault(); document.querySelector<HTMLInputElement>('[data-global-search]')?.focus(); return; }
      if (event.key.toLowerCase() === 'g') { setLeader(true); window.setTimeout(() => setLeader(false), 900); return; }
      if (leader && event.key.toLowerCase() === 'd') { event.preventDefault(); setLeader(false); router.push('/dashboard'); }
      if (leader && event.key.toLowerCase() === 'l') { event.preventDefault(); setLeader(false); router.push('/lobs'); }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [leader, router]);

  return (
    <Modal open={open} onClose={() => setOpen(false)} title="Keyboard shortcuts">
      <div className="space-y-3" aria-live="polite">
        {[['/', 'Focus search'], ['g d', 'Go to dashboard'], ['g l', 'Go to LOBs'], ['?', 'Show shortcuts']].map(([keys, label]) => (
          <div key={keys} className="flex items-center justify-between gap-6"><kbd className="rounded bg-slate-100 px-2 py-1 font-mono dark:bg-slate-800">{keys}</kbd><span>{label}</span></div>
        ))}
        <Button onClick={() => setOpen(false)}>Close</Button>
      </div>
    </Modal>
  );
}
