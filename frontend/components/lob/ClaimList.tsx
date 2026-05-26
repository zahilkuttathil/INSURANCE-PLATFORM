import { Badge } from '@/components/ui/Badge';
import type { PersonaKey } from '@/lib/types';

export interface ClaimListProps {
  title: string;
  personaKey: PersonaKey;
}

const SAMPLE = [
  { id: 'CLM-1001', name: 'Alex Johnson', status: 'In review', tone: 'info' as const },
  { id: 'CLM-1002', name: 'Priya Patel', status: 'Pending info', tone: 'warning' as const },
  { id: 'CLM-1003', name: 'Marco Silva', status: 'New', tone: 'neutral' as const },
];

export function ClaimList({ title }: ClaimListProps) {
  return (
    <div className="flex h-full flex-col">
      <div className="border-b border-slate-200 px-3 sm:px-4 py-3">
        <h2 className="text-sm sm:text-base font-semibold text-slate-900">{title}</h2>
        <p className="text-xs text-slate-500">{SAMPLE.length} items</p>
      </div>
      <ul className="flex-1 overflow-y-auto divide-y divide-slate-100">
        {SAMPLE.map((c) => (
          <li key={c.id}>
            <button
              type="button"
              className="
                flex w-full items-center justify-between
                min-h-tap px-3 sm:px-4 py-2
                text-left hover:bg-slate-50
                focus:outline-none focus:ring-2 focus:ring-inset focus:ring-brand-500
              "
            >
              <span className="min-w-0">
                <span className="block text-sm font-semibold text-slate-900 truncate">
                  {c.name}
                </span>
                <span className="block text-xs text-slate-500">{c.id}</span>
              </span>
              <Badge tone={c.tone}>{c.status}</Badge>
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
