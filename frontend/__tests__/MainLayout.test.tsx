import { render, screen } from '@testing-library/react';
import { MainLayout } from '@/components/layout/MainLayout';

jest.mock('next/navigation', () => ({
  usePathname: () => '/dashboard',
}));

describe('MainLayout', () => {
  it('renders the responsive shell: header, hidden-on-mobile sidebar (lg:flex), main, and mobile bottom nav (md:hidden)', () => {
    render(
      <MainLayout>
        <div data-testid="content">LOB</div>
      </MainLayout>,
    );

    expect(screen.getByRole('banner')).toBeInTheDocument();
    expect(screen.getByRole('main')).toBeInTheDocument();
    expect(screen.getByTestId('content')).toBeInTheDocument();

    // Persistent sidebar — desktop only (lg breakpoint)
    const sidebars = document.querySelectorAll('aside');
    const persistent = Array.from(sidebars).find((el) =>
      el.className.includes('hidden') && el.className.includes('lg:flex'),
    );
    expect(persistent).toBeDefined();

    // Bottom nav is rendered and hides on md+
    expect(screen.getByTestId('bottom-nav').className).toMatch(/md:hidden/);
  });
});
