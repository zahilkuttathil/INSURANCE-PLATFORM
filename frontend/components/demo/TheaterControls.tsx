'use client';

import { Button } from '@/components/ui/Button';
import { cn } from '@/lib/cn';

interface TheaterControlsProps {
  playing: boolean;
  currentIndex: number;
  total: number;
  onPlayPause: () => void;
  onNext: () => void;
  onRestart: () => void;
  onSelect: (index: number) => void;
}

export function TheaterControls({ playing, currentIndex, total, onPlayPause, onNext, onRestart, onSelect }: TheaterControlsProps) {
  return (
    <section aria-label="Demo theater controls" className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-700 dark:bg-slate-900">
      <div className="flex flex-wrap items-center gap-2">
        <Button onClick={onPlayPause} aria-pressed={playing}>{playing ? 'Pause' : 'Play'}</Button>
        <Button variant="secondary" onClick={onNext}>Skip</Button>
        <Button variant="ghost" onClick={onRestart}>Restart</Button>
        <span className="ms-auto text-sm text-slate-600 dark:text-slate-300">Scene {currentIndex + 1} of {total}</span>
      </div>
      <ol className="mt-4 grid grid-cols-5 gap-2" aria-label="Scene timeline">
        {Array.from({ length: total }, (_, index) => (
          <li key={index}>
            <button
              type="button"
              onClick={() => onSelect(index)}
              aria-label={`Go to scene ${index + 1}`}
              className={cn('h-2 w-full rounded-full bg-slate-200 transition focus:outline-none focus-visible:ring-2 focus-visible:ring-brand-500 dark:bg-slate-700', index <= currentIndex && 'bg-brand-600 dark:bg-brand-400')}
            />
          </li>
        ))}
      </ol>
    </section>
  );
}
