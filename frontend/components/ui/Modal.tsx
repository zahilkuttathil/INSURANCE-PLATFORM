'use client';

import { useCallback, useEffect, useRef } from 'react';
import { cn } from '@/lib/cn';

export interface ModalProps {
  open: boolean;
  onClose: () => void;
  title?: string;
  children: React.ReactNode;
  className?: string;
}

const FOCUSABLE =
  'a[href], area[href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), button:not([disabled]), [tabindex]:not([tabindex="-1"])';

export function Modal({ open, onClose, title, children, className }: ModalProps) {
  const ref = useRef<HTMLDivElement>(null);

  const handleKey = useCallback(
    (e: KeyboardEvent) => {
      if (!open) return;
      if (e.key === 'Escape') {
        onClose();
        return;
      }
      if (e.key !== 'Tab' || !ref.current) return;
      const focusable = ref.current.querySelectorAll<HTMLElement>(FOCUSABLE);
      if (focusable.length === 0) return;
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    },
    [open, onClose],
  );

  useEffect(() => {
    if (!open) return;
    document.addEventListener('keydown', handleKey);
    // Focus first focusable element after mount
    const t = window.setTimeout(() => {
      const focusable = ref.current?.querySelectorAll<HTMLElement>(FOCUSABLE);
      focusable?.[0]?.focus();
    }, 0);
    return () => {
      document.removeEventListener('keydown', handleKey);
      window.clearTimeout(t);
    };
  }, [open, handleKey]);

  if (!open) return null;

  return (
    <div
      className={cn(
        'fixed inset-0 z-50',
        'flex items-end md:items-center justify-center',
      )}
    >
      <button
        type="button"
        aria-label="Close dialog overlay"
        className="absolute inset-0 bg-black/50"
        onClick={onClose}
      />
      <div
        ref={ref}
        role="dialog"
        aria-modal="true"
        aria-label={title}
        className={cn(
          'relative w-full md:max-w-2xl',
          'bg-white',
          'rounded-t-2xl md:rounded-lg',
          'max-h-[90vh] md:max-h-[85vh] overflow-y-auto',
          'p-4 sm:p-6',
          'shadow-xl',
          className,
        )}
      >
        {title && (
          <h2 className="mb-3 sm:mb-4 text-lg sm:text-xl font-semibold text-slate-900">{title}</h2>
        )}
        {children}
      </div>
    </div>
  );
}
