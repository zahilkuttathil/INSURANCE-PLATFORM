'use client';

import { useState } from 'react';
import { cn } from '@/lib/cn';

export interface TabItem {
  id: string;
  label: string;
  content: React.ReactNode;
}

export interface TabsProps {
  items: TabItem[];
  defaultId?: string;
}

export function Tabs({ items, defaultId }: TabsProps) {
  const [active, setActive] = useState(defaultId ?? items[0]?.id);

  return (
    <div className="w-full">
      <div
        role="tablist"
        className="
          flex overflow-x-auto
          border-b border-slate-200
          -mx-3 sm:mx-0
          px-3 sm:px-0
        "
      >
        {items.map((t) => {
          const selected = t.id === active;
          return (
            <button
              key={t.id}
              type="button"
              role="tab"
              id={`tab-${t.id}`}
              aria-selected={selected}
              aria-controls={`panel-${t.id}`}
              onClick={() => setActive(t.id)}
              className={cn(
                'min-h-tap px-4 text-sm sm:text-base font-medium',
                'whitespace-nowrap border-b-2 -mb-px',
                'focus:outline-none focus:ring-2 focus:ring-brand-500',
                selected
                  ? 'border-brand-600 text-brand-700'
                  : 'border-transparent text-slate-600 hover:text-slate-900',
              )}
            >
              {t.label}
            </button>
          );
        })}
      </div>
      {items.map((t) => (
        <div
          key={t.id}
          role="tabpanel"
          id={`panel-${t.id}`}
          aria-labelledby={`tab-${t.id}`}
          hidden={t.id !== active}
          className="py-3 sm:py-4"
        >
          {t.content}
        </div>
      ))}
    </div>
  );
}
