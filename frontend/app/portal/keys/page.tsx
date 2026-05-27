'use client';
import { useState } from 'react';
import { PortalShell } from '@/components/portal/PortalShell';
import { initialKeys, type ApiKeyStatus } from '@/components/portal/portal-data';
import { Button } from '@/components/ui/Button';
type Key = (typeof initialKeys)[number];
export default function ApiKeysPage() {
  const [keys, setKeys] = useState<Key[]>(initialKeys);
  const issue = () => setKeys([{ id: `key-${Date.now()}`, name: 'New launch key', prefix: `fsi_live_${Math.random().toString(16).slice(2, 6).toUpperCase()}`, status: 'active' as ApiKeyStatus, lastRotated: new Date().toISOString().slice(0, 10), recentUsage: 'No usage yet' }, ...keys]);
  const update = (id: string, status: ApiKeyStatus) => setKeys(keys.map((key) => key.id === id ? { ...key, status, lastRotated: status === 'rotating' ? new Date().toISOString().slice(0, 10) : key.lastRotated } : key));
  return <PortalShell title="API key management" description="Issue keys for new integrations, rotate credentials on schedule, and revoke stale launch keys."><div className="flex justify-end"><Button onClick={issue}>Issue API key</Button></div><div className="space-y-3">{keys.map((key) => <article key={key.id} className="rounded-lg border bg-white p-4 shadow-sm"><div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between"><div><h2 className="font-semibold">{key.name}</h2><p className="font-mono text-sm text-slate-600">{key.prefix}••••••••</p><p className="text-sm">Last rotated {key.lastRotated} · Recent usage: {key.recentUsage}</p><span className="mt-2 inline-flex rounded-full bg-slate-100 px-2 py-1 text-xs capitalize">{key.status}</span></div><div className="flex flex-wrap gap-2"><Button variant="secondary" onClick={() => update(key.id, 'rotating')}>Rotate</Button><Button variant="danger" onClick={() => update(key.id, 'revoked')}>Revoke</Button></div></div></article>)}</div></PortalShell>;
}
