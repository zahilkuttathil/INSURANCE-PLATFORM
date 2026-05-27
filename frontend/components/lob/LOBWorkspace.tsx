'use client';
import { useEffect, useMemo, useState } from 'react';
import { ClaimDetail } from './ClaimDetail';
import { ClaimList } from './ClaimList';
import { ChatPanel } from './ChatPanel';
import { useAdjudicateClaim, useClaim, useClaims } from '@/lib/query/hooks';
import { SectionErrorBoundary } from '@/components/a11y/SectionErrorBoundary';
import type { ClaimDomain } from '@/lib/api/types';

export function LOBWorkspace({ title, domain, personaKey }: { title: string; domain: ClaimDomain; personaKey: string }) {
  const list = useClaims({ domain, page_size: 125 }); const [selectedId, setSelectedId] = useState<string>(); const adjudicate = useAdjudicateClaim();
  const claims = useMemo(() => list.data?.items ?? [], [list.data]);
  useEffect(() => { if (!selectedId && claims[0]) setSelectedId(claims[0].id); }, [claims, selectedId]);
  const detail = useClaim(selectedId);
  return <div className="flex h-full w-full flex-col md:flex-row"><aside className="max-h-[45vh] w-full border-b border-slate-200 md:max-h-none md:w-80 md:border-b-0 md:border-r lg:w-96 dark:border-slate-800"><SectionErrorBoundary label="claim-list"><ClaimList title={`${title} Queue`} claims={claims} selectedId={selectedId} onSelect={setSelectedId} isLoading={list.isLoading} isRefetching={list.isRefetching} onRefresh={() => list.refetch()} onAdjudicate={(id) => adjudicate.mutate({ id, input: { decision: 'pend' } })} /></SectionErrorBoundary></aside><main className="min-w-0 flex-1 overflow-y-auto"><SectionErrorBoundary label="claim-detail"><ClaimDetail claim={detail.data} onChanged={() => { list.refetch(); detail.refetch(); }} /></SectionErrorBoundary></main><aside className="hidden w-96 overflow-y-auto border-l border-slate-200 lg:block dark:border-slate-800"><SectionErrorBoundary label="chat-panel"><ChatPanel personaKey={personaKey} claimId={selectedId} /></SectionErrorBoundary></aside></div>;
}
