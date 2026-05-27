'use client';

import { useEffect, useState } from 'react';
import { Button } from '@/components/ui/Button';

type BeforeInstallPromptEvent = Event & { prompt: () => Promise<void>; userChoice: Promise<{ outcome: 'accepted' | 'dismissed' }> };

export function InstallPrompt() {
  const [event, setEvent] = useState<BeforeInstallPromptEvent | null>(null);
  useEffect(() => {
    const handler = (installEvent: Event) => { installEvent.preventDefault(); setEvent(installEvent as BeforeInstallPromptEvent); };
    window.addEventListener('beforeinstallprompt', handler);
    return () => window.removeEventListener('beforeinstallprompt', handler);
  }, []);
  if (!event) return null;
  return <Button variant="secondary" size="sm" onClick={async () => { await event.prompt(); setEvent(null); }}>Install app</Button>;
}
