export type ApiKeyStatus = 'active' | 'rotating' | 'revoked';
export const usageSummary = {
  requestsToday: 18420,
  errorRate: 0.7,
  quotaUsed: 68,
  plan: 'Pro',
  renewalDate: '2026-02-01',
  days: [
    { day: 'Mon', requests: 11200, errors: 92 }, { day: 'Tue', requests: 13900, errors: 81 },
    { day: 'Wed', requests: 15120, errors: 101 }, { day: 'Thu', requests: 16880, errors: 119 },
    { day: 'Fri', requests: 18420, errors: 130 }, { day: 'Sat', requests: 12100, errors: 70 },
    { day: 'Sun', requests: 9900, errors: 44 },
  ],
  endpoints: [
    { path: '/api/claims/adjudicate', calls: 4212, p95: '240ms' },
    { path: '/api/policies/validate', calls: 3701, p95: '180ms' },
    { path: '/api/voice/session', calls: 1982, p95: '420ms' },
    { path: '/api/admin/tenants', calls: 318, p95: '310ms' },
  ],
};
export const initialKeys = [
  { id: 'key-live-claims', name: 'Claims production', prefix: 'fsi_live_9A2F', status: 'active' as ApiKeyStatus, lastRotated: '2026-01-05', recentUsage: '4,212 calls today' },
  { id: 'key-sandbox', name: 'Sandbox integrations', prefix: 'fsi_test_33BC', status: 'active' as ApiKeyStatus, lastRotated: '2025-12-18', recentUsage: '842 calls today' },
  { id: 'key-legacy', name: 'Legacy migration', prefix: 'fsi_live_781D', status: 'rotating' as ApiKeyStatus, lastRotated: '2025-11-21', recentUsage: '52 calls today' },
];
export const teamMembers = [
  { name: 'Priya Raman', email: 'priya@example.com', role: 'admin' },
  { name: 'Marco Silva', email: 'marco@example.com', role: 'operator' },
  { name: 'Nora Chen', email: 'nora@example.com', role: 'viewer' },
];
