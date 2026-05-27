import { screen } from '@testing-library/react';
jest.mock('@/app/dashboard/DashboardChart', () => ({ DashboardChart: () => <div>Chart ready</div> }));
import DashboardPage from '@/app/dashboard/page';
import { renderWithQuery } from './test-utils';

test('Dashboard renders KPI cards from mock data', async () => { global.fetch = jest.fn().mockResolvedValue({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ open_claims: 42, pending_payments: 7, approval_rate_7d: 0.82, avg_adjudication_hours: 3.4, trend: [{ day: 'Mon', claims: 5, approvals: 4 }] })) }) as jest.Mock; renderWithQuery(<DashboardPage />); expect(await screen.findByText('42')).toBeInTheDocument(); expect(screen.getByText('Pending payments')).toBeInTheDocument(); expect(screen.getByText('82%')).toBeInTheDocument(); });
test('Dashboard shows loading placeholders before KPIs', () => { global.fetch = jest.fn(() => new Promise(() => undefined)) as jest.Mock; renderWithQuery(<DashboardPage />); expect(screen.getByText(/Insurance Operations Dashboard/i)).toBeInTheDocument(); expect(screen.getAllByText('—').length).toBeGreaterThan(0); });

