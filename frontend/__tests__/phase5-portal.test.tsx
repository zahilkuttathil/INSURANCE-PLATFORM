import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import PortalPage from '@/app/portal/page';
import ApiKeysPage from '@/app/portal/keys/page';
import UsagePage from '@/app/portal/usage/page';
import TeamPage from '@/app/portal/team/page';
import OnboardingPage from '@/app/onboarding/page';
import { searchHelp } from '@/lib/help/center';
import { createTour, currentStep, nextStep, previousStep, personaTours, shouldStartTour } from '@/lib/tour/manager';

jest.mock('next/link', () => ({ __esModule: true, default: ({ children, href, ...props }: any) => <a href={href} {...props}>{children}</a> }));
jest.mock('recharts', () => ({ ResponsiveContainer: ({ children }: any) => <div data-testid="responsive">{children}</div>, AreaChart: ({ children }: any) => <div>{children}</div>, Area: () => <div />, CartesianGrid: () => <div />, Tooltip: () => <div />, XAxis: () => <div />, YAxis: () => <div /> }));

describe('Phase 5 portal pages', () => {
  test('portal landing renders self-service hub', () => { render(<PortalPage />); expect(screen.getByText('Self-service hub')).toBeInTheDocument(); expect(screen.getByText('Secure API keys')).toBeInTheDocument(); });
  test('portal has launch metrics', () => { render(<PortalPage />); expect(screen.getByText('Requests today')).toBeInTheDocument(); expect(screen.getByRole('progressbar', { name: 'Monthly quota' })).toBeInTheDocument(); });
  test('keys page renders existing keys', () => { render(<ApiKeysPage />); expect(screen.getByText('Claims production')).toBeInTheDocument(); expect(screen.getAllByText(/Last rotated/)).toHaveLength(3); });
  test('issue key flow adds a key', () => { render(<ApiKeysPage />); fireEvent.click(screen.getByText('Issue API key')); expect(screen.getByText('New launch key')).toBeInTheDocument(); });
  test('rotate key flow updates status', () => { render(<ApiKeysPage />); fireEvent.click(screen.getAllByText('Rotate')[0]); expect(screen.getAllByText('rotating').length).toBeGreaterThan(0); });
  test('revoke key flow updates status', () => { render(<ApiKeysPage />); fireEvent.click(screen.getAllByText('Revoke')[0]); expect(screen.getByText('revoked')).toBeInTheDocument(); });
  test('usage page renders chart', () => { render(<UsagePage />); expect(screen.getByTestId('usage-chart')).toBeInTheDocument(); expect(screen.getByText('Top endpoints')).toBeInTheDocument(); });
  test('usage page renders top endpoint', () => { render(<UsagePage />); expect(screen.getByText('/api/claims/adjudicate')).toBeInTheDocument(); });
  test('team page renders members', () => { render(<TeamPage />); expect(screen.getByText('Priya Raman')).toBeInTheDocument(); });
  test('team invite flow appends member', () => { render(<TeamPage />); fireEvent.change(screen.getByLabelText('Invite email'), { target: { value: 'new@example.com' } }); fireEvent.click(screen.getByText('Invite')); expect(screen.getByText('Invitation sent to new@example.com')).toBeInTheDocument(); });
});

describe('Phase 5 onboarding wizard', () => {
  beforeEach(() => { global.fetch = jest.fn().mockResolvedValue({ ok: true, json: async () => ({ id: 'tenant-1' }) }) as jest.Mock; });
  test('starts on company info', () => { render(<OnboardingPage />); expect(screen.getByLabelText('Company name')).toBeInTheDocument(); });
  test('moves to primary contact', () => { render(<OnboardingPage />); fireEvent.click(screen.getByText('Next')); expect(screen.getByLabelText('Primary contact')).toBeInTheDocument(); });
  test('moves to lines of business', () => { render(<OnboardingPage />); fireEvent.click(screen.getByText('Next')); fireEvent.click(screen.getByText('Next')); expect(screen.getByLabelText('Lines of business')).toBeInTheDocument(); });
  test('moves to compliance choices', () => { render(<OnboardingPage />); for (let i=0;i<3;i++) fireEvent.click(screen.getByText('Next')); expect(screen.getByLabelText('Compliance frameworks')).toBeInTheDocument(); });
  test('moves to confirm step', () => { render(<OnboardingPage />); for (let i=0;i<4;i++) fireEvent.click(screen.getByText('Next')); expect(screen.getByText('Confirm + provision')).toBeInTheDocument(); });
  test('back returns to previous step', () => { render(<OnboardingPage />); fireEvent.click(screen.getByText('Next')); fireEvent.click(screen.getByText('Back')); expect(screen.getByLabelText('Company name')).toBeInTheDocument(); });
  test('submits tenant provisioning', async () => { render(<OnboardingPage />); for (let i=0;i<4;i++) fireEvent.click(screen.getByText('Next')); fireEvent.click(screen.getByText('Provision tenant')); await waitFor(() => expect(screen.getByText(/Tenant provisioning started/)).toBeInTheDocument()); });
});

describe('Phase 5 help and tours', () => {
  test('help search returns all on empty query', () => expect(searchHelp('')).toHaveLength(20));
  test('help search finds OSFI article', () => expect(searchHelp('osfi')[0].title).toBe('OSFI B-20 guide'));
  test('help fuzzy search finds billing', () => expect(searchHelp('bllng')[0].title).toBe('Billing summary'));
  test('persona tours each have six steps', () => { expect(personaTours['life-health']).toHaveLength(6); expect(personaTours.mortgage).toHaveLength(6); });
  test('tour starts at first step', () => { const tour = createTour('mortgage'); expect(currentStep(tour)?.id).toBe('mortgage-dashboard'); });
  test('tour advances to next step', () => { const tour = nextStep(createTour('auto')); expect(tour.index).toBe(1); });
  test('tour previous clamps at zero', () => { const tour = previousStep(createTour('property-casualty')); expect(tour.index).toBe(0); });
  test('tour completes at last step', () => { let tour = createTour('life-health'); for (let i=0;i<6;i++) tour = nextStep(tour); expect(tour.completed).toBe(true); });
  test('first login should start tour', () => expect(shouldStartTour(null)).toBe(true));
  test('returning user should not start tour', () => expect(shouldStartTour('2026-01-01')).toBe(false));
});
