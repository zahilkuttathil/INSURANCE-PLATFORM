import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Modal } from '@/components/ui/Modal';

describe('Modal', () => {
  it('renders when open, focuses first focusable, and traps Tab focus', async () => {
    const onClose = jest.fn();
    render(
      <Modal open onClose={onClose} title="Confirm">
        <button>First</button>
        <button>Second</button>
        <button>Third</button>
      </Modal>,
    );

    expect(screen.getByRole('dialog')).toBeInTheDocument();

    // Allow useEffect timeout to run
    await new Promise((r) => setTimeout(r, 10));

    const first = screen.getByRole('button', { name: /first/i });
    const third = screen.getByRole('button', { name: /third/i });
    expect(first).toHaveFocus();

    // Shift+Tab from first → wraps to last (third)
    third.focus();
    await userEvent.tab(); // forward from last should wrap to first
    expect(first).toHaveFocus();
  });

  it('closes on Escape', async () => {
    const onClose = jest.fn();
    render(
      <Modal open onClose={onClose} title="x">
        <button>ok</button>
      </Modal>,
    );
    await userEvent.keyboard('{Escape}');
    expect(onClose).toHaveBeenCalled();
  });
});
