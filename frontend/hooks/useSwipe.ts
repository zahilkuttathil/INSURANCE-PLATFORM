'use client';

import { useRef } from 'react';

export interface SwipeHandlers {
  onSwipeLeft?: () => void;
  onSwipeRight?: () => void;
  onSwipeUp?: () => void;
  onSwipeDown?: () => void;
  threshold?: number;
}

/**
 * Returns touch handlers for detecting horizontal/vertical swipes.
 * Spread the result onto an element: <div {...useSwipe({...})} />
 */
export function useSwipe(handlers: SwipeHandlers) {
  const start = useRef<{ x: number; y: number } | null>(null);
  const threshold = handlers.threshold ?? 40;

  return {
    onTouchStart: (e: React.TouchEvent) => {
      const t = e.touches[0];
      start.current = { x: t.clientX, y: t.clientY };
    },
    onTouchEnd: (e: React.TouchEvent) => {
      if (!start.current) return;
      const t = e.changedTouches[0];
      const dx = t.clientX - start.current.x;
      const dy = t.clientY - start.current.y;
      start.current = null;
      if (Math.abs(dx) > Math.abs(dy)) {
        if (dx > threshold) handlers.onSwipeRight?.();
        else if (dx < -threshold) handlers.onSwipeLeft?.();
      } else {
        if (dy > threshold) handlers.onSwipeDown?.();
        else if (dy < -threshold) handlers.onSwipeUp?.();
      }
    },
  };
}
