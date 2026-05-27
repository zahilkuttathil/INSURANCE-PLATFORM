import type { AdjudicationRequest, AdjudicationResult, ChatRequest, ChatResponse, Claim, ClaimCreateInput, DashboardKpis, ListClaimsParams, LoginRequest, LoginResponse, PaginatedResponse, Payment, Policy, PolicyValidationResult, ReferenceData } from './types';

const TOKEN_KEY = 'fsi.jwt';
const BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? '/api';

type QueryValue = string | number | boolean | undefined;
export interface ApiOptions extends Omit<RequestInit, 'body'> { body?: unknown; anonymous?: boolean; }
export class ApiError extends Error { constructor(message: string, public status: number, public data: unknown) { super(message); } }

export function getToken(): string | null { if (typeof window === 'undefined') return null; return window.localStorage.getItem(TOKEN_KEY); }
export function setToken(token: string): void { if (typeof window !== 'undefined') window.localStorage.setItem(TOKEN_KEY, token); }
export function clearToken(): void { if (typeof window !== 'undefined') window.localStorage.removeItem(TOKEN_KEY); }
export function isAuthenticated(): boolean { return !!getToken(); }
export function getProductionCookieAuthHint(): 'httpOnly-cookie-ready' { return 'httpOnly-cookie-ready'; }

function withQuery(path: string, params?: object): string { const qs = new URLSearchParams(); Object.entries(params ?? {}).forEach(([k, v]) => { const value = v as QueryValue; if (value !== undefined) qs.set(k, String(value)); }); const query = qs.toString(); return query ? `${path}?${query}` : path; }
function correlationId(): string { return `web-${Date.now()}-${Math.random().toString(16).slice(2)}`; }
function safeJson(text: string): unknown { try { return JSON.parse(text); } catch { return text; } }

export async function api<T>(path: string, opts: ApiOptions = {}): Promise<T> {
  const { body, anonymous, headers, ...rest } = opts;
  const finalHeaders: Record<string, string> = { Accept: 'application/json', 'x-correlation-id': correlationId(), ...(body !== undefined ? { 'Content-Type': 'application/json' } : {}), ...((headers as Record<string, string> | undefined) ?? {}) };
  if (!anonymous) { const token = getToken(); if (token) finalHeaders.Authorization = `Bearer ${token}`; }
  const url = path.startsWith('http') ? path : `${BASE}${path.startsWith('/') ? path : `/${path}`}`;
  const res = await fetch(url, { ...rest, headers: finalHeaders, body: body !== undefined ? JSON.stringify(body) : undefined, credentials: 'include' });
  const text = await res.text(); const data = text ? safeJson(text) : null;
  if (res.status === 401) { clearToken(); if (typeof window !== 'undefined') window.dispatchEvent(new CustomEvent('fsi:logout')); throw new ApiError('Session expired. Please sign in again.', 401, data); }
  if (!res.ok) throw new ApiError(`API ${res.status} ${res.statusText}`, res.status, data);
  return data as T;
}

export const auth = { login: (input: LoginRequest) => api<LoginResponse>('/auth/login', { method: 'POST', body: input, anonymous: true }) };
export const claims = {
  list: (params?: ListClaimsParams) => api<PaginatedResponse<Claim>>(withQuery('/claims', params)),
  get: (id: string) => api<Claim>(`/claims/${id}`),
  create: (input: ClaimCreateInput) => api<Claim>('/claims', { method: 'POST', body: input }),
  adjudicate: (id: string, input: AdjudicationRequest = {}) => api<AdjudicationResult>(`/claims/${id}/adjudicate`, { method: 'POST', body: input }),
  approve: (id: string, notes?: string) => api<AdjudicationResult>(`/claims/${id}/approve`, { method: 'POST', body: { notes } }),
  deny: (id: string, notes?: string) => api<AdjudicationResult>(`/claims/${id}/deny`, { method: 'POST', body: { notes } }),
};
export const policies = { list: () => api<PaginatedResponse<Policy>>('/policies'), get: (id: string) => api<Policy>(`/policies/${id}`), validate: (id: string, payload: unknown) => api<PolicyValidationResult>(`/policies/${id}/validate`, { method: 'POST', body: payload }) };
export const payments = { list: () => api<PaginatedResponse<Payment>>('/payments'), get: (id: string) => api<Payment>(`/payments/${id}`), approve: (id: string) => api<Payment>(`/payments/${id}/approve`, { method: 'POST' }) };
export const underwriting = { listApplications: () => api<PaginatedResponse<Claim>>('/underwriting/applications'), getApplication: (id: string) => api<Claim>(`/underwriting/applications/${id}`), decide: (id: string, decision: string) => api<Claim>(`/underwriting/applications/${id}/decision`, { method: 'POST', body: { decision } }) };
export const referenceData = { get: () => api<ReferenceData>('/reference-data') };
export const dashboard = { kpis: () => api<DashboardKpis>('/dashboard/kpis') };
export const copilot = { chat: (input: ChatRequest) => api<ChatResponse>('/copilot/chat', { method: 'POST', body: input }) };

