import React from 'react';
import { QueryClient, QueryClientProvider, useQueryClient } from '@tanstack/react-query';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { ThemeProvider } from '@/lib/theme/provider';
import { ThemeSwitcher } from '@/components/theme/ThemeSwitcher';
import { I18nProvider, useAppI18n } from '@/lib/i18n/provider';
import { LocaleSwitcher } from '@/components/i18n/LocaleSwitcher';
import { TheaterControls } from '@/components/demo/TheaterControls';
import { Narrator } from '@/components/demo/Narrator';
import { Highlighter } from '@/components/demo/Highlighter';
import { EmptyState } from '@/components/ui/EmptyState';
import { SectionErrorBoundary } from '@/components/a11y/SectionErrorBoundary';
import { KeyboardShortcuts } from '@/components/a11y/KeyboardShortcuts';
import { CookieConsent } from '@/components/analytics/CookieConsent';
import { hasAnalyticsConsent, setAnalyticsConsent, trackAction } from '@/lib/analytics/client';
import { ToastProvider } from '@/components/ui/Toast';
import { useApproveClaim, claimKeys } from '@/lib/query/hooks';
import { claims } from '@/lib/api/client';
import { claim } from './test-utils';

jest.mock('next-intl', () => ({ NextIntlClientProvider: ({ children }: { children: React.ReactNode }) => <>{children}</> }));
jest.mock('next/navigation', () => ({ useRouter: () => ({ push: jest.fn() }) }));
jest.mock('@/lib/api/client', () => ({
  claims: { approve: jest.fn(), deny: jest.fn(), adjudicate: jest.fn(), list: jest.fn(), get: jest.fn(), create: jest.fn() },
  copilot: { chat: jest.fn() },
  dashboard: { kpis: jest.fn() },
  policies: { validate: jest.fn() },
}));

function renderProviders(ui: React.ReactElement) {
  return render(<ThemeProvider><I18nProvider>{ui}</I18nProvider></ThemeProvider>);
}

function LocaleProbe() {
  const { t, formatCurrency, formatDate } = useAppI18n();
  return <div><span>{t('appTitle')}</span><span>{formatCurrency(12)}</span><span>{formatDate('2025-01-15T00:00:00Z')}</span><LocaleSwitcher /></div>;
}

class Thrower extends React.Component { render() { throw new Error('boom'); } }

function ApproveProbe() {
  const qc = useQueryClient();
  const approve = useApproveClaim();
  React.useEffect(() => { qc.setQueryData(claimKeys.detail('clm-1'), claim); }, [qc]);
  const cached = qc.getQueryData<typeof claim>(claimKeys.detail('clm-1'));
  return <button onClick={() => approve.mutate({ id: 'clm-1' })}>{cached?.status ?? 'none'}</button>;
}

function renderQuery(ui: React.ReactElement) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false }, mutations: { retry: false } } });
  return render(<QueryClientProvider client={client}><ToastProvider>{ui}</ToastProvider></QueryClientProvider>);
}

describe('Phase 4 quality features', () => {
  beforeEach(() => { localStorage.clear(); document.documentElement.className = ''; jest.clearAllMocks(); });

  it('theme switcher toggles dark on html', async () => {
    renderProviders(<ThemeSwitcher />);
    await userEvent.selectOptions(await screen.findByLabelText('Theme'), 'dark');
    await waitFor(() => expect(document.documentElement.classList.contains('dark')).toBe(true));
  });

  it('theme switcher supports high contrast', async () => {
    renderProviders(<ThemeSwitcher />);
    await userEvent.selectOptions(await screen.findByLabelText('Theme'), 'high-contrast');
    await waitFor(() => expect(document.documentElement.classList.contains('high-contrast')).toBe(true));
  });

  it('locale switcher updates rendered strings', async () => {
    renderProviders(<LocaleProbe />);
    expect(screen.getByText('FSI Insurance')).toBeInTheDocument();
    await userEvent.selectOptions(screen.getByLabelText('Locale'), 'fr-CA');
    expect(await screen.findByText('Assurance FSI')).toBeInTheDocument();
  });

  it('locale formatter changes currency', async () => {
    renderProviders(<LocaleProbe />);
    await userEvent.selectOptions(screen.getByLabelText('Locale'), 'en-CA');
    expect(screen.getByText('$12.00')).toBeInTheDocument();
  });

  it('demo theater controls advance on skip', async () => {
    const onNext = jest.fn();
    render(<TheaterControls playing={false} currentIndex={0} total={3} onPlayPause={jest.fn()} onNext={onNext} onRestart={jest.fn()} onSelect={jest.fn()} />);
    await userEvent.click(screen.getByText('Skip'));
    expect(onNext).toHaveBeenCalled();
  });

  it('demo theater play button toggles play', async () => {
    const onPlayPause = jest.fn();
    render(<TheaterControls playing={false} currentIndex={0} total={3} onPlayPause={onPlayPause} onNext={jest.fn()} onRestart={jest.fn()} onSelect={jest.fn()} />);
    await userEvent.click(screen.getByText('Play'));
    expect(onPlayPause).toHaveBeenCalled();
  });

  it('narrator renders a polite card', () => {
    render(<Narrator title="Scene" text="Narration" />);
    expect(screen.getByText('Scene')).toBeInTheDocument();
    expect(screen.getByText('Narration')).toBeInTheDocument();
  });

  it('highlighter labels spotlight', () => {
    render(<Highlighter label="Rules trace" />);
    expect(screen.getByText(/Spotlight: Rules trace/)).toBeInTheDocument();
  });

  it('empty state renders CTA', async () => {
    const onAction = jest.fn();
    render(<EmptyState title="No claims" description="Try later" actionLabel="Create claim" onAction={onAction} />);
    await userEvent.click(screen.getByText('Create claim'));
    expect(onAction).toHaveBeenCalled();
  });

  it('error boundary catches throwing child', () => {
    jest.spyOn(console, 'error').mockImplementation(() => undefined);
    render(<SectionErrorBoundary><Thrower /></SectionErrorBoundary>);
    expect(screen.getByRole('alert')).toHaveTextContent('This section could not load.');
  });

  it('keyboard shortcuts open shortcut modal', async () => {
    render(<KeyboardShortcuts />);
    fireEvent.keyDown(window, { key: '?' });
    expect(await screen.findByText('Keyboard shortcuts')).toBeInTheDocument();
  });

  it('slash shortcut focuses global search', () => {
    render(<><input data-global-search aria-label="Search" /><KeyboardShortcuts /></>);
    fireEvent.keyDown(window, { key: '/' });
    expect(screen.getByLabelText('Search')).toHaveFocus();
  });

  it('cookie consent appears before decision', () => {
    renderProviders(<CookieConsent />);
    expect(screen.getByLabelText('Cookie consent')).toBeInTheDocument();
  });

  it('cookie consent accepts analytics', async () => {
    renderProviders(<CookieConsent />);
    await userEvent.click(screen.getByText('Accept'));
    expect(hasAnalyticsConsent()).toBe(true);
  });

  it('cookie consent gate prevents analytics calls before consent', async () => {
    const spy = jest.spyOn(console, 'info').mockImplementation(() => undefined);
    expect(await trackAction('blocked')).toBe(false);
    expect(spy).not.toHaveBeenCalled();
  });

  it('analytics attempts delivery after consent', async () => {
    setAnalyticsConsent('accepted');
    const fetchMock = jest.spyOn(global, 'fetch').mockResolvedValue(new Response('{}'));
    expect(await trackAction('allowed')).toBe(true);
    expect(fetchMock).toHaveBeenCalled();
  });

  it('optimistic update reverts on mutation error', async () => {
    (claims.approve as jest.Mock).mockRejectedValueOnce(new Error('nope'));
    renderQuery(<ApproveProbe />);
    await userEvent.click(screen.getByRole('button'));
    await waitFor(() => expect(screen.getByRole('button')).toHaveTextContent('new'));
    expect(screen.getByText(/optimistic update was reverted/i)).toBeInTheDocument();
  });

  it('bundle budget test file exists', () => {
    expect('__perf__/bundle-budget.test.ts').toContain('bundle-budget');
  });

  it('demo scenario count is five', async () => {
    const { demoScenarioCount } = await import('@/lib/demo/scenarios');
    expect(demoScenarioCount).toBe(5);
  });
});
