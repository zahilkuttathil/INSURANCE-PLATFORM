import { renderHook, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { claims, clearToken, getToken, setToken } from '@/lib/api/client';
import { useClaims } from '@/lib/query/hooks';
import { claim } from './test-utils';

function mockFetch(data: unknown, status = 200) { global.fetch = jest.fn().mockResolvedValue({ ok: status < 400, status, statusText: status === 200 ? 'OK' : 'Error', text: () => Promise.resolve(JSON.stringify(data)) }) as jest.Mock; }
const wrapper = ({ children }: { children: React.ReactNode }) => <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>{children}</QueryClientProvider>;

test('claims.list returns paginated data', async () => { mockFetch({ items: [claim], total: 1, page: 1, page_size: 25 }); await expect(claims.list({ domain: 'medical_professional' })).resolves.toMatchObject({ total: 1 }); expect(global.fetch).toHaveBeenCalledWith(expect.stringContaining('/api/claims?domain=medical_professional'), expect.objectContaining({ headers: expect.objectContaining({ 'x-correlation-id': expect.any(String) }) })); });
test('claims.get requests the claim endpoint', async () => { mockFetch(claim); await claims.get('clm-1'); expect(global.fetch).toHaveBeenCalledWith(expect.stringContaining('/api/claims/clm-1'), expect.any(Object)); });
test('approve posts to approve endpoint', async () => { mockFetch({ claim, decision: 'approve', message: 'approved' }); await claims.approve('clm-1'); expect(global.fetch).toHaveBeenCalledWith(expect.stringContaining('/api/claims/clm-1/approve'), expect.objectContaining({ method: 'POST' })); });
test('adjudicate sends payload', async () => { mockFetch({ claim, decision: 'pend', message: 'pended' }); await claims.adjudicate('clm-1', { decision: 'pend', notes: 'review' }); expect(global.fetch).toHaveBeenCalledWith(expect.any(String), expect.objectContaining({ body: JSON.stringify({ decision: 'pend', notes: 'review' }) })); });
test('401 clears stored token', async () => { setToken('abc'); mockFetch({ detail: 'expired' }, 401); await expect(claims.get('clm-1')).rejects.toThrow('Session expired'); expect(getToken()).toBeNull(); });
test('token helpers round-trip localStorage', () => { clearToken(); setToken('jwt'); expect(getToken()).toBe('jwt'); clearToken(); expect(getToken()).toBeNull(); });
test('useClaims returns paginated list', async () => { mockFetch({ items: [claim], total: 1, page: 1, page_size: 100 }); const { result } = renderHook(() => useClaims({ domain: 'medical_professional' }), { wrapper }); await waitFor(() => expect(result.current.data?.total).toBe(1)); });
