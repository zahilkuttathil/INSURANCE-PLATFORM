import type { Metric } from 'web-vitals';
type VitalsModule = { onCLS: (cb: (m: Metric) => void) => void; onLCP: (cb: (m: Metric) => void) => void; onINP: (cb: (m: Metric) => void) => void; onFID?: (cb: (m: Metric) => void) => void; };
export function reportWebVitals(endpoint = process.env.NEXT_PUBLIC_WEB_VITALS_ENDPOINT): void {
  if (typeof window === 'undefined') return;
  const handle = (metric: Metric) => { console.info('[web-vitals]', metric.name, Math.round(metric.value)); if (endpoint) void fetch(endpoint, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(metric), keepalive: true }).catch(() => undefined); };
  void import('web-vitals').then((mod) => { try { const vitals = mod as unknown as VitalsModule; vitals.onCLS(handle); vitals.onLCP(handle); vitals.onINP(handle); vitals.onFID?.(handle); } catch { console.info('[web-vitals] unavailable in this runtime'); } });
}
