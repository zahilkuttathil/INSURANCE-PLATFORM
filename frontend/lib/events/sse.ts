import type { Claim } from '@/lib/api/types';
export interface ActivityEvent { id: string; type: 'claim' | 'adjudication' | 'payment'; title: string; timestamp: string; }
export interface EventSubscription { close: () => void; }
function fromClaim(claim: Claim): ActivityEvent { return { id: `claim-${claim.id}-${claim.updated_at}`, type: claim.status === 'approved' || claim.status === 'denied' ? 'adjudication' : 'claim', title: `${claim.claim_number} ${claim.status.replaceAll('_', ' ')}`, timestamp: claim.updated_at }; }
export function subscribeActivityEvents(onEvent: (event: ActivityEvent) => void, onError?: () => void): EventSubscription {
  if (typeof window !== 'undefined' && 'EventSource' in window) {
    const source = new EventSource('/api/events/stream');
    source.onmessage = (message) => { try { onEvent(JSON.parse(message.data) as ActivityEvent); } catch { onError?.(); } };
    source.onerror = () => { source.close(); onError?.(); startPolling(onEvent); };
    return { close: () => source.close() };
  }
  return startPolling(onEvent);
}
export function startPolling(onEvent: (event: ActivityEvent) => void, intervalMs = 10_000): EventSubscription {
  let since = new Date(Date.now() - 60_000).toISOString();
  let stopped = false;
  const poll = async () => { if (stopped) return; try { const res = await fetch(`/api/claims?updated_since=${encodeURIComponent(since)}`); if (res.ok) { const data = await res.json() as { items?: Claim[] }; const claims = data.items ?? []; claims.forEach((claim) => onEvent(fromClaim(claim))); if (claims[0]?.updated_at) since = claims[0].updated_at; } } catch { } };
  void poll(); const id = window.setInterval(poll, intervalMs);
  return { close: () => { stopped = true; window.clearInterval(id); } };
}
