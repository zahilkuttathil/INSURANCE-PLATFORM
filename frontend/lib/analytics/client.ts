export type AnalyticsEvent = { type: 'page_view' | 'action' | 'error'; name: string; route?: string; metadata?: Record<string, string | number | boolean> };

const CONSENT_KEY = 'fsi-cookie-consent';

export function hasAnalyticsConsent() {
  if (typeof window === 'undefined') return false;
  if (navigator.doNotTrack === '1') return false;
  return window.localStorage.getItem(CONSENT_KEY) === 'accepted';
}

export function setAnalyticsConsent(decision: 'accepted' | 'declined') {
  window.localStorage.setItem(CONSENT_KEY, decision);
}

export function getAnalyticsConsent() {
  if (typeof window === 'undefined') return null;
  return window.localStorage.getItem(CONSENT_KEY) as 'accepted' | 'declined' | null;
}

export async function trackEvent(event: AnalyticsEvent) {
  if (!hasAnalyticsConsent()) return false;
  const payload = { ...event, timestamp: new Date().toISOString() };
  if (process.env.NODE_ENV === 'development') {
    console.info('[analytics]', payload);
    return true;
  }
  try {
    await fetch('/api/metrics/events', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(payload), keepalive: true });
    return true;
  } catch (error) {
    console.warn('analytics event failed', error);
    return false;
  }
}

export const trackPageView = (route: string) => trackEvent({ type: 'page_view', name: 'page_view', route });
export const trackAction = (name: string, metadata?: AnalyticsEvent['metadata']) => trackEvent({ type: 'action', name, metadata });
export const trackError = (name: string, metadata?: AnalyticsEvent['metadata']) => trackEvent({ type: 'error', name, metadata });
