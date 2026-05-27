import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import SandboxPage from '@/app/sandbox/page';
import { NotificationCenter } from '@/components/notifications/NotificationCenter';
import { notificationManager } from '@/lib/notifications/manager';
import { Button } from '@/components/ui/Button';
import { Modal } from '@/components/ui/Modal';
import { ClaimList } from '@/components/lob/ClaimList';
import { claim } from './test-utils';
import axe from 'axe-core';

describe('Phase 3 UI flows', () => {
  beforeEach(() => { global.fetch = jest.fn().mockResolvedValue(new Response(JSON.stringify({ histogram: [{ bucket: 'a', count: 1 }], ci: [1, 2], rows: [], heatmap: [], reserve: 1 }), { status: 200, headers: { 'content-type': 'application/json' } })); });
  afterEach(() => jest.restoreAllMocks());
  test('Sandbox severity form sends API call shape', async () => { render(<SandboxPage />); fireEvent.click(screen.getByText('Run projection')); await waitFor(() => expect(fetch).toHaveBeenCalledWith('/api/actuarial/severity-projection', expect.objectContaining({ method: 'POST', body: expect.stringContaining('claim_ids') }))); });
  test('Sandbox stress form sends API call shape', async () => { render(<SandboxPage />); fireEvent.click(screen.getAllByText('STRESS')[0]); fireEvent.click(screen.getByText('Run stress')); await waitFor(() => expect(fetch).toHaveBeenCalledWith('/api/actuarial/stress-testing', expect.objectContaining({ method: 'POST', body: expect.stringContaining('inflation_pct') }))); });
  test('NotificationCenter displays unread notification', async () => { render(<NotificationCenter />); notificationManager.notify('Claim updated', 'CLM-1 approved'); fireEvent.click(screen.getByLabelText('Notifications')); expect(await screen.findByText('Claim updated')).toBeInTheDocument(); });
  test('Button axe scan has zero violations', async () => { const { container } = render(<Button>Save</Button>); const result = await axe.run(container); expect(result.violations).toHaveLength(0); });
  test('Modal axe scan has zero violations', async () => { const { container } = render(<Modal open onClose={() => undefined} title="Modal title"><Button>Close</Button></Modal>); const result = await axe.run(container); expect(result.violations).toHaveLength(0); });
  test('ClaimList axe scan has zero violations', async () => { const { container } = render(<ClaimList title="Claims" claims={[claim]} onSelect={() => undefined} onAdjudicate={() => undefined} />); const result = await axe.run(container); expect(result.violations).toHaveLength(0); });
});
