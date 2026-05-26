'use client';
import { useEffect, useState } from 'react';
import { startMockWorker } from './mock-server';
export function MswProvider({ children }: { children: React.ReactNode }) {
  const [ready, setReady] = useState(process.env.NEXT_PUBLIC_USE_MSW !== 'true');
  useEffect(() => { if (process.env.NEXT_PUBLIC_USE_MSW === 'true') startMockWorker().finally(() => setReady(true)); }, []);
  return ready ? <>{children}</> : null;
}
