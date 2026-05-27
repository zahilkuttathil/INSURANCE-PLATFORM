'use client';

import { useRef, useState } from 'react';

export function PullToRefresh({ children, onRefresh }: { children: React.ReactNode; onRefresh: () => Promise<unknown> | unknown }) {
  const start = useRef<number | null>(null);
  const [pulling, setPulling] = useState(false);
  return (
    <div onTouchStart={(event) => { if (window.scrollY === 0) start.current = event.touches[0].clientY; }} onTouchMove={(event) => { if (start.current !== null && event.touches[0].clientY - start.current > 55) setPulling(true); }} onTouchEnd={async () => { if (pulling) { await onRefresh(); if ('vibrate' in navigator) navigator.vibrate(20); } setPulling(false); start.current = null; }}>
      {pulling && <div className="py-2 text-center text-xs text-brand-700">Release to refresh</div>}
      {children}
    </div>
  );
}
