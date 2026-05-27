'use client';
import { useState } from 'react';
import { Card } from '@/components/ui/Card';
const rows = ['claims', 'payments', 'system'];
export default function NotificationSettingsPage() { const [digest, setDigest] = useState(true); return <div className="min-h-full overflow-y-auto p-4 md:p-6"><div className="mx-auto max-w-3xl space-y-4"><h1 className="text-3xl font-bold">Notification preferences</h1><Card><label className="flex items-center gap-3"><input type="checkbox" checked={digest} onChange={(e) => setDigest(e.target.checked)} /> Email digest opt-in</label></Card>{rows.map((row) => <Card key={row}><h2 className="font-semibold capitalize">{row}</h2><div className="mt-3 grid gap-2 md:grid-cols-3">{['In-app','Email','Push'].map((channel) => <label key={channel} className="flex items-center gap-2"><input type="checkbox" defaultChecked={channel !== 'Push'} /> {channel}</label>)}</div></Card>)}</div></div>; }
