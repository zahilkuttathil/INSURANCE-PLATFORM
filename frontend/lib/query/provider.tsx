'use client';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useState } from 'react';
import { AuthProvider } from '@/lib/auth/context';
import { MswProvider } from '@/lib/api/msw-provider';
import { ServiceWorkerRegistrar } from './service-worker';
import { ToastProvider } from '@/components/ui/Toast';
import { WebVitalsReporter } from '@/components/perf/WebVitalsReporter';
import { DevAxe } from '@/components/a11y/DevAxe';
import { ThemeProvider } from '@/lib/theme/provider';
import { I18nProvider } from '@/lib/i18n/provider';
import { CookieConsent } from '@/components/analytics/CookieConsent';
import { KeyboardShortcuts } from '@/components/a11y/KeyboardShortcuts';

export function AppProviders({ children }: { children: React.ReactNode }) {
  const [client] = useState(() => new QueryClient({ defaultOptions: { queries: { staleTime: 30_000, retry: 1 } } }));
  return <ThemeProvider><I18nProvider><QueryClientProvider client={client}><AuthProvider><MswProvider><ToastProvider><ServiceWorkerRegistrar /><WebVitalsReporter /><DevAxe /><KeyboardShortcuts />{children}<CookieConsent /></ToastProvider></MswProvider></AuthProvider></QueryClientProvider></I18nProvider></ThemeProvider>;
}
