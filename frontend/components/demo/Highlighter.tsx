import { cn } from '@/lib/cn';

export function Highlighter({ label, className }: { label: string; className?: string }) {
  return (
    <div className={cn('pointer-events-none rounded-2xl border-2 border-amber-400 bg-amber-100/50 p-4 shadow-[0_0_0_9999px_rgba(15,23,42,0.25)] dark:bg-amber-300/20', className)}>
      <span className="inline-flex rounded-full bg-amber-400 px-3 py-1 text-xs font-bold uppercase tracking-wide text-amber-950">Spotlight: {label}</span>
    </div>
  );
}
