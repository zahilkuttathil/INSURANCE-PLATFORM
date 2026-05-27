import { cn } from '@/lib/cn';
export function TranscriptBubble({ text, final, confidence }: { text: string; final?: boolean; confidence?: number }) {
  return <div className={cn('rounded-2xl px-4 py-3 text-sm shadow-sm', final ? 'bg-brand-50 text-brand-950' : 'bg-slate-100 text-slate-700')} aria-live={final ? 'polite' : 'assertive'}><p>{text || 'Listening…'}</p>{confidence !== undefined && <span className="mt-1 inline-block text-xs text-slate-500">{Math.round(confidence * 100)}% confidence</span>}</div>;
}
