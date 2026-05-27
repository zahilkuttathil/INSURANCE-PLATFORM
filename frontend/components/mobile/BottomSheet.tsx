'use client';

import { Modal } from '@/components/ui/Modal';

export function BottomSheet({ open, title, children, onClose }: { open: boolean; title: string; children: React.ReactNode; onClose: () => void }) {
  return <Modal open={open} onClose={onClose} title={title} className="md:hidden">{children}</Modal>;
}
