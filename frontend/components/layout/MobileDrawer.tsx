'use client';

import { useEffect } from 'react';
import { cn } from '@/lib/cn';

interface MobileDrawerProps {
  open: boolean;
  onClose: () => void;
  children: React.ReactNode;
}

export function MobileDrawer({ open, onClose, children }: MobileDrawerProps) {
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [open, onClose]);

  return (
    <div
      aria-hidden={!open}
      className={cn(
        'fixed inset-0 z-40 lg:hidden',
        open ? 'pointer-events-auto' : 'pointer-events-none',
      )}
    >
      <button
        type="button"
        aria-label="Close navigation drawer overlay"
        onClick={onClose}
        className={cn(
          'absolute inset-0 bg-black/40 transition-opacity',
          open ? 'opacity-100' : 'opacity-0',
        )}
      />
      <aside
        role="dialog"
        aria-modal="true"
        aria-label="Navigation drawer"
        className={cn(
          'absolute inset-y-0 left-0',
          'w-72 max-w-[85%]',
          'bg-white shadow-xl',
          'transform transition-transform',
          open ? 'translate-x-0' : '-translate-x-full',
        )}
      >
        <div className="flex h-14 items-center justify-between border-b border-slate-200 px-3">
          <span className="font-semibold">Menu</span>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close navigation drawer"
            className="
              inline-flex items-center justify-center
              min-h-tap min-w-tap
              rounded-md text-slate-700 hover:bg-slate-100
              focus:outline-none focus:ring-2 focus:ring-brand-500
            "
          >
            <svg
              xmlns="http://www.w3.org/2000/svg"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              className="h-5 w-5"
              aria-hidden="true"
            >
              <line x1="18" y1="6" x2="6" y2="18" />
              <line x1="6" y1="6" x2="18" y2="18" />
            </svg>
          </button>
        </div>
        <div className="h-[calc(100%-3.5rem)] overflow-y-auto">{children}</div>
      </aside>
    </div>
  );
}
