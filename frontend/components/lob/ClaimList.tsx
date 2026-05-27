'use client';
import { useEffect, useMemo, useRef, useState } from 'react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { EmptyState } from '@/components/ui/EmptyState';
import { RefetchIndicator } from '@/components/ui/RefetchIndicator';
import { Skeleton } from '@/components/ui/Skeleton';
import { PullToRefresh } from '@/components/mobile/PullToRefresh';
import type { Claim } from '@/lib/api/types';

interface ClaimListProps { title: string; claims: Claim[]; selectedId?: string; onSelect: (id: string) => void; onAdjudicate: (id: string) => void; isLoading?: boolean; isRefetching?: boolean; onRefresh?: () => Promise<unknown> | unknown; }
const statusTone = { new: 'neutral', triaged: 'info', in_review: 'info', pending_info: 'warning', approved: 'success', denied: 'danger', closed: 'neutral' } as const;
const ROW = 86;
export function ClaimList({ title, claims, selectedId, onSelect, onAdjudicate, isLoading, isRefetching, onRefresh }: ClaimListProps) {
  const viewport = useRef<HTMLUListElement>(null); const [range, setRange] = useState({ start: 0, end: 30 });
  useEffect(() => { const node = viewport.current; if (!node) return; const update = () => { const visible = Math.ceil(node.clientHeight / ROW) + 8; const start = Math.max(0, Math.floor(node.scrollTop / ROW) - 4); setRange({ start, end: Math.min(claims.length, start + visible) }); }; update(); node.addEventListener('scroll', update); window.addEventListener('resize', update); return () => { node.removeEventListener('scroll', update); window.removeEventListener('resize', update); }; }, [claims.length]);
  const visible = useMemo(() => (claims.length >= 100 ? claims.slice(range.start, range.end) : claims), [claims, range]);
  const list = <ul ref={viewport} className="relative flex-1 overflow-y-auto divide-y divide-slate-100 dark:divide-slate-800" style={claims.length >= 100 ? { height: '100%' } : undefined}>{claims.length >= 100 && <li aria-hidden style={{ height: range.start * ROW }} />}{visible.map((claim) => <ClaimRow key={claim.id} claim={claim} selected={claim.id === selectedId} onSelect={onSelect} onAdjudicate={onAdjudicate} />)}{claims.length >= 100 && <li aria-hidden style={{ height: Math.max(0, claims.length - range.end) * ROW }} />}</ul>;
  return <div className="flex h-full min-h-[20rem] flex-col"><div className="border-b border-slate-200 px-3 py-3 sm:px-4 dark:border-slate-800"><div className="flex items-center justify-between gap-2"><h2 className="text-sm font-semibold text-slate-900 sm:text-base dark:text-white">{title}</h2><RefetchIndicator active={isRefetching} /></div><p className="text-xs text-slate-500">{isLoading ? 'Loading…' : `${claims.length} items`}</p></div>{isLoading ? <div className="space-y-3 p-3">{Array.from({ length: 5 }, (_, i) => <Skeleton key={i} className="h-20 w-full" />)}</div> : claims.length === 0 ? <EmptyState title="No claims match this view" description="Try adjusting filters or create a new claim for intake." actionLabel="Create claim" /> : <PullToRefresh onRefresh={onRefresh ?? (() => undefined)}>{list}</PullToRefresh>}</div>;
}
function ClaimRow({ claim, selected, onSelect, onAdjudicate }: { claim: Claim; selected: boolean; onSelect: (id: string) => void; onAdjudicate: (id: string) => void }) {
  const [open, setOpen] = useState(false); const startX = useRef<number | null>(null);
  return <li className="relative overflow-hidden bg-white dark:bg-slate-900" onPointerDown={(e) => { startX.current = e.clientX; }} onPointerUp={(e) => { if (startX.current !== null && startX.current - e.clientX > 45) setOpen(true); startX.current = null; }}><div className="absolute inset-y-0 right-0 flex items-center bg-brand-600 px-2"><Button size="sm" onClick={() => onAdjudicate(claim.id)} className="bg-brand-700">Adjudicate</Button></div><button type="button" onClick={() => onSelect(claim.id)} className={`relative flex min-h-[86px] w-full items-center justify-between gap-3 px-3 py-3 text-left transition-transform focus:outline-none focus:ring-2 focus:ring-inset focus:ring-brand-500 sm:px-4 ${selected ? 'bg-brand-50 dark:bg-brand-950' : 'bg-white hover:bg-slate-50 dark:bg-slate-900 dark:hover:bg-slate-800'} ${open ? '-translate-x-32' : ''}`}><span className="min-w-0"><span className="block truncate text-sm font-semibold text-slate-900">{claim.claimant.name}</span><span className="block text-xs text-slate-500">{claim.claim_number} • {claim.domain.replaceAll('_', ' ')}</span><span className="block text-xs text-slate-600">${claim.amount.toLocaleString()} • {Math.round(claim.confidence * 100)}% confidence</span></span><Badge tone={statusTone[claim.status]}>{claim.status.replaceAll('_', ' ')}</Badge></button></li>;
}
