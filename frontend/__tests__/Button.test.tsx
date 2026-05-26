import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Button } from '@/components/ui/Button';

describe('Button', () => {
  it('renders children and responds to clicks', async () => {
    const onClick = jest.fn();
    render(<Button onClick={onClick}>Save claim</Button>);

    const btn = screen.getByRole('button', { name: /save claim/i });
    expect(btn).toBeInTheDocument();

    await userEvent.click(btn);
    expect(onClick).toHaveBeenCalledTimes(1);
  });

  it('enforces a 48px minimum tap target via min-h-tap', () => {
    render(<Button>Tap</Button>);
    const btn = screen.getByRole('button', { name: /tap/i });
    expect(btn.className).toMatch(/min-h-tap/);
  });
});
