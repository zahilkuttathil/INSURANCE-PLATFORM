import { render, screen } from '@testing-library/react';
import { BottomNav } from '@/components/layout/BottomNav';

jest.mock('next/navigation', () => ({
  usePathname: () => '/',
}));

describe('BottomNav', () => {
  it('renders only on small screens (md:hidden) and exposes the 5-tab nav', () => {
    render(<BottomNav />);
    const nav = screen.getByTestId('bottom-nav');
    expect(nav).toBeInTheDocument();
    // Critical responsive class — hidden at md and up.
    expect(nav.className).toMatch(/\bmd:hidden\b/);

    for (const label of ['Inbox', 'Current', 'Chat', 'Stats', 'Settings']) {
      expect(screen.getByText(label)).toBeInTheDocument();
    }
  });
});
