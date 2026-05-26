import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { claims, copilot, dashboard, policies } from '@/lib/api/client';
import type { AdjudicationRequest, ChatRequest, ClaimCreateInput, ListClaimsParams } from '@/lib/api/types';

export const claimKeys = { all: ['claims'] as const, list: (p?: ListClaimsParams) => ['claims', p] as const, detail: (id?: string) => ['claim', id] as const };
export function useClaims(params?: ListClaimsParams) { return useQuery({ queryKey: claimKeys.list(params), queryFn: () => claims.list(params) }); }
export function useClaim(id?: string) { return useQuery({ queryKey: claimKeys.detail(id), queryFn: () => claims.get(id ?? ''), enabled: !!id }); }
export function useCreateClaim() { const qc = useQueryClient(); return useMutation({ mutationFn: (input: ClaimCreateInput) => claims.create(input), onSuccess: () => qc.invalidateQueries({ queryKey: claimKeys.all }) }); }
export function useAdjudicateClaim() { const qc = useQueryClient(); return useMutation({ mutationFn: ({ id, input }: { id: string; input?: AdjudicationRequest }) => claims.adjudicate(id, input), onSuccess: (res) => { qc.invalidateQueries({ queryKey: claimKeys.all }); qc.setQueryData(claimKeys.detail(res.claim.id), res.claim); } }); }
export function useApproveClaim() { const qc = useQueryClient(); return useMutation({ mutationFn: ({ id, notes }: { id: string; notes?: string }) => claims.approve(id, notes), onSuccess: (res) => { qc.invalidateQueries({ queryKey: claimKeys.all }); qc.setQueryData(claimKeys.detail(res.claim.id), res.claim); } }); }
export function useDenyClaim() { const qc = useQueryClient(); return useMutation({ mutationFn: ({ id, notes }: { id: string; notes?: string }) => claims.deny(id, notes), onSuccess: (res) => { qc.invalidateQueries({ queryKey: claimKeys.all }); qc.setQueryData(claimKeys.detail(res.claim.id), res.claim); } }); }
export function usePolicyValidation() { return useMutation({ mutationFn: ({ policyId, payload }: { policyId: string; payload: unknown }) => policies.validate(policyId, payload) }); }
export function useChat() { return useMutation({ mutationFn: (input: ChatRequest) => copilot.chat(input) }); }
export function useDashboardKpis() { return useQuery({ queryKey: ['dashboard-kpis'], queryFn: dashboard.kpis }); }
