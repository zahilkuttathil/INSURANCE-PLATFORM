'use client';

import { useEffect } from 'react';
import { Button } from '@/components/ui/Button';
import { trackError } from '@/lib/analytics/client';

export default function GlobalError({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  useEffect(() => { trackError('route_error', { message: error.message, digest: error.digest ?? '' }); }, [error]);
  return <div role="alert" className="m-6 rounded-2xl border border-red-200 bg-red-50 p-6 text-red-950"><h1 className="text-xl font-bold">Something went wrong</h1><p className="mt-2 text-sm">The route failed safely. No claim data was changed.</p><Button className="mt-4" onClick={reset}>Try again</Button></div>;
}
