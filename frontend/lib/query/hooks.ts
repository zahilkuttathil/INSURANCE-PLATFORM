import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useToast } from '@/components/ui/Toast';
import { claims, copilot, dashboard, policies } from '@/lib/api/client';
import type { AdjudicationRequest, ChatRequest, Claim, ClaimCreateInput, ListClaimsParams } from '@/lib/api/types';

export const claimKeys = { all: ['claims'] as const, list: (p?: ListClaimsParams) => ['claims', p] as const, detail: (id?: string) => ['claim', id] as const };
export function useClaims(params?: ListClaimsParams) { return useQuery({ queryKey: claimKeys.list(params), queryFn: () => claims.list(params) }); }
export function useClaim(id?: string) { return useQuery({ queryKey: claimKeys.detail(id), queryFn: () => claims.get(id ?? ''), enabled: !!id }); }
export function useCreateClaim() { const qc = useQueryClient(); return useMutation({ mutationFn: (input: ClaimCreateInput) => claims.create(input), onSuccess: () => qc.invalidateQueries({ queryKey: claimKeys.all }) }); }
function useOptimisticClaimStatus(status: Claim['status']) {
  const qc = useQueryClient();
  const toast = useToast();
  return {
    async onMutate({ id }: { id: string }) {
      await qc.cancelQueries({ queryKey: claimKeys.all });
      const previousDetail = qc.getQueryData<Claim>(claimKeys.detail(id));
      qc.setQueryData<Claim>(claimKeys.detail(id), (old) => old ? { ...old, status } : old);
      qc.setQueriesData<{ items: Claim[] }>({ queryKey: claimKeys.all }, (old) => old?.items ? { ...old, items: old.items.map((claim) => claim.id === id ? { ...claim, status } : claim) } : old);
      if ('vibrate' in navigator) navigator.vibrate(15);
      return { previousDetail };
    },
    onError(_error: Error, variables: { id: string }, context?: { previousDetail?: Claim }) {
      if (context?.previousDetail) qc.setQueryData(claimKeys.detail(variables.id), context.previousDetail);
      qc.invalidateQueries({ queryKey: claimKeys.all });
      toast.show('Action failed. The optimistic update was reverted.', 'danger');
    },
    onSuccess(res: { claim: Claim }) {
      qc.invalidateQueries({ queryKey: claimKeys.all });
      qc.setQueryData(claimKeys.detail(res.claim.id), res.claim);
    },
  };
}
export function useAdjudicateClaim() { const optimistic = useOptimisticClaimStatus('in_review'); return useMutation({ mutationFn: ({ id, input }: { id: string; input?: AdjudicationRequest }) => claims.adjudicate(id, input), ...optimistic }); }
export function useApproveClaim() { const optimistic = useOptimisticClaimStatus('approved'); return useMutation({ mutationFn: ({ id, notes }: { id: string; notes?: string }) => claims.approve(id, notes), ...optimistic }); }
export function useDenyClaim() { const optimistic = useOptimisticClaimStatus('denied'); return useMutation({ mutationFn: ({ id, notes }: { id: string; notes?: string }) => claims.deny(id, notes), ...optimistic }); }
export function usePolicyValidation() { return useMutation({ mutationFn: ({ policyId, payload }: { policyId: string; payload: unknown }) => policies.validate(policyId, payload) }); }
export function useChat() { return useMutation({ mutationFn: (input: ChatRequest) => copilot.chat(input) }); }
export function useDashboardKpis() { return useQuery({ queryKey: ['dashboard-kpis'], queryFn: dashboard.kpis }); }
