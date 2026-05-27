'use client';
import { useMemo, useState } from 'react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Card, CardBody, CardHeader, CardTitle } from '@/components/ui/Card';
import { Tabs, type TabItem } from '@/components/ui/Tabs';
import type { Claim } from '@/lib/api/types';
import { useApproveClaim, useDenyClaim } from '@/lib/query/hooks';
import { AdjudicateButton } from './AdjudicateButton';
import { UploadZone } from '@/components/documents/UploadZone';
import { DocumentList } from '@/components/documents/DocumentList';

interface ClaimDetailProps { claim?: Claim; onChanged?: () => void; }
export function ClaimDetail({ claim, onChanged }: ClaimDetailProps) {
  const approve = useApproveClaim(); const deny = useDenyClaim(); const [open, setOpen] = useState('Overview');
  const items = useMemo<TabItem[]>(() => claim ? [
    { id: 'overview', label: 'Overview', content: <Overview claim={claim} /> },
    { id: 'line-items', label: 'Line Items', content: <ul className="space-y-2">{claim.line_items.map((i) => <li className="rounded-md border p-3" key={i.id}><b>{i.code}</b> — {i.description}<span className="float-right">${i.allowed_amount.toLocaleString()}</span></li>)}</ul> },
    { id: 'documents', label: 'Documents', content: <div className="space-y-4"><UploadZone claimId={claim.id} onUploaded={onChanged} /><DocumentList claimId={claim.id} documents={claim.documents} /></div> },
    { id: 'rules', label: 'Rule Executions', content: <ul className="space-y-2">{claim.rule_executions.map((r) => <li className="rounded-md border p-3" key={r.id}><Badge tone={r.passed ? 'success' : 'warning'}>{r.passed ? 'Passed' : 'Review'}</Badge><span className="ml-2 font-medium">{r.rule_name}</span><p className="text-sm text-slate-600">{r.message}</p></li>)}</ul> },
    { id: 'payments', label: 'Payment History', content: <ul className="space-y-2">{claim.payment_history.map((p) => <li className="rounded-md border p-3" key={p.id}>${p.amount.toLocaleString()} {p.currency}<Badge className="ml-2">{p.status}</Badge></li>)}</ul> },
  ] : [], [claim, onChanged]);
  if (!claim) return <div className="p-6 text-slate-600">Select a claim to review.</div>;
  const after = () => { onChanged?.(); };
  return <div className="mx-auto w-full max-w-5xl space-y-4 px-3 py-4 sm:px-4 md:px-6"><div className="sticky top-0 z-10 -mx-3 flex flex-col gap-3 border-b bg-white/95 px-3 py-3 sm:-mx-4 sm:px-4 md:-mx-6 md:flex-row md:items-center md:justify-between md:px-6"><div><h1 className="text-xl font-bold text-slate-900 sm:text-2xl">Claim {claim.claim_number}</h1><p className="text-sm text-slate-600">{claim.claimant.name} • {claim.summary}</p></div><div className="flex flex-col gap-2 sm:flex-row"><AdjudicateButton claimId={claim.id} onDone={after} /><Button onClick={() => approve.mutate({ id: claim.id }, { onSuccess: after })}>Approve</Button><Button variant="danger" onClick={() => deny.mutate({ id: claim.id }, { onSuccess: after })}>Deny</Button></div></div><div className="hidden md:block"><Tabs items={items} /></div><div className="space-y-2 md:hidden">{items.map((item) => <section className="rounded-lg border bg-white" key={item.id}><button type="button" className="min-h-tap w-full px-4 text-left font-semibold" onClick={() => setOpen(open === item.label ? '' : item.label)}>{item.label}</button>{open === item.label && <div className="border-t p-3">{item.content}</div>}</section>)}</div></div>;
}
function Overview({ claim }: { claim: Claim }) { return <div className="grid grid-cols-1 gap-3 sm:grid-cols-2"><Card><CardHeader><CardTitle>Claimant</CardTitle></CardHeader><CardBody>{claim.claimant.name}<br />{claim.claimant.email}</CardBody></Card><Card><CardHeader><CardTitle>Policy</CardTitle></CardHeader><CardBody>{claim.policy.policy_number}<br />Limit ${claim.policy.coverage_limit.toLocaleString()}</CardBody></Card><Card><CardHeader><CardTitle>Risk</CardTitle></CardHeader><CardBody><Badge tone={claim.risk_tier === 'high' ? 'danger' : claim.risk_tier === 'medium' ? 'warning' : 'success'}>{claim.risk_tier}</Badge> {Math.round(claim.confidence * 100)}% confidence</CardBody></Card><Card><CardHeader><CardTitle>Amount</CardTitle></CardHeader><CardBody>${claim.amount.toLocaleString()} {claim.currency}</CardBody></Card></div>; }
