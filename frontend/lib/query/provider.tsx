'use client';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useState } from 'react';
import { AuthProvider } from '@/lib/auth/context';
import { MswProvider } from '@/lib/api/msw-provider';
import { ServiceWorkerRegistrar } from './service-worker';
import { ToastProvider } from '@/components/ui/Toast';
import { WebVitalsReporter } from '@/components/perf/WebVitalsReporter';
import { DevAxe } from '@/components/a11y/DevAxe';

export function AppProviders({ children }: { children: React.ReactNode }) {
  const [client] = useState(() => new QueryClient({ defaultOptions: { queries: { staleTime: 30_000, retry: 1 } } }));
  return <QueryClientProvider client={client}><AuthProvider><MswProvider><ToastProvider><ServiceWorkerRegistrar /><WebVitalsReporter /><DevAxe />{children}</ToastProvider></MswProvider></AuthProvider></QueryClientProvider>;
}
