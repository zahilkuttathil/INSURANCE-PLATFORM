'use client';
import { Button } from '@/components/ui/Button';
import { useAdjudicateClaim } from '@/lib/query/hooks';
export function AdjudicateButton({ claimId, onDone }: { claimId: string; onDone?: () => void }) { const mutation = useAdjudicateClaim(); return <Button variant="secondary" disabled={mutation.isPending} onClick={() => { if (window.confirm('Run adjudication rules for this claim?')) mutation.mutate({ id: claimId, input: { decision: 'pend', notes: 'Frontend adjudication requested' } }, { onSuccess: onDone }); }}>{mutation.isPending ? 'Adjudicating…' : 'Adjudicate'}</Button>; }
