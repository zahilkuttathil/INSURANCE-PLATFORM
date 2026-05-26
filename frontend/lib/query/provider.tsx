'use client';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useState } from 'react';
import { AuthProvider } from '@/lib/auth/context';
import { MswProvider } from '@/lib/api/msw-provider';
import { ServiceWorkerRegistrar } from './service-worker';

export function AppProviders({ children }: { children: React.ReactNode }) {
  const [client] = useState(() => new QueryClient({ defaultOptions: { queries: { staleTime: 30_000, retry: 1 } } }));
  return <QueryClientProvider client={client}><AuthProvider><MswProvider><ServiceWorkerRegistrar />{children}</MswProvider></AuthProvider></QueryClientProvider>;
}
