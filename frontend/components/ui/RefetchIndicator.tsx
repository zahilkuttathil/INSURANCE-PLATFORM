export function RefetchIndicator({ active, label = 'Refreshing' }: { active?: boolean; label?: string }) {
  if (!active) return null;
  return <span className="inline-flex items-center gap-1 text-xs text-brand-700 dark:text-brand-300" aria-live="polite"><span className="h-2 w-2 animate-pulse rounded-full bg-brand-600" />{label}</span>;
}
