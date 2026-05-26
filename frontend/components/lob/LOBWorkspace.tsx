'use client';
import { useEffect, useMemo, useState } from 'react';
import { ClaimDetail } from './ClaimDetail';
import { ClaimList } from './ClaimList';
import { ChatPanel } from './ChatPanel';
import { useAdjudicateClaim, useClaim, useClaims } from '@/lib/query/hooks';
import type { ClaimDomain } from '@/lib/api/types';

export function LOBWorkspace({ title, domain, personaKey }: { title: string; domain: ClaimDomain; personaKey: string }) {
  const list = useClaims({ domain, page_size: 125 }); const [selectedId, setSelectedId] = useState<string>(); const adjudicate = useAdjudicateClaim();
  const claims = useMemo(() => list.data?.items ?? [], [list.data]);
  useEffect(() => { if (!selectedId && claims[0]) setSelectedId(claims[0].id); }, [claims, selectedId]);
  const detail = useClaim(selectedId);
  return <div className="flex h-full w-full flex-col md:flex-row"><aside className="max-h-[45vh] w-full border-b border-slate-200 md:max-h-none md:w-80 md:border-b-0 md:border-r lg:w-96"><ClaimList title={`${title} Queue`} claims={claims} selectedId={selectedId} onSelect={setSelectedId} isLoading={list.isLoading} onAdjudicate={(id) => adjudicate.mutate({ id, input: { decision: 'pend' } })} /></aside><main className="min-w-0 flex-1 overflow-y-auto"><ClaimDetail claim={detail.data} onChanged={() => { list.refetch(); detail.refetch(); }} /></main><aside className="hidden w-96 overflow-y-auto border-l border-slate-200 lg:block"><ChatPanel personaKey={personaKey} claimId={selectedId} /></aside></div>;
}
