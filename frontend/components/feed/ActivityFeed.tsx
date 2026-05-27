'use client';
import { useEffect, useMemo, useRef, useState } from 'react';
import { subscribeActivityEvents, type ActivityEvent } from '@/lib/events/sse';
export function ActivityFeed() {
  const [events, setEvents] = useState<ActivityEvent[]>([]); const [sound, setSound] = useState(false); const seen = useRef(new Set<string>());
  useEffect(() => subscribeActivityEvents((event) => { if (seen.current.has(event.id)) return; seen.current.add(event.id); setEvents((prev) => [event, ...prev].slice(0, 20)); if (sound) void new Audio('/notification.mp3').play().catch(() => undefined); }).close, [sound]);
  const grouped = useMemo(() => events, [events]);
  return <aside className="rounded-lg border bg-white"><div className="flex items-center justify-between border-b p-3"><h2 className="font-semibold text-slate-900">Live activity</h2><label className="text-xs text-slate-600"><input type="checkbox" checked={sound} onChange={(e) => setSound(e.target.checked)} className="mr-1" />Sound</label></div><ul className="max-h-96 space-y-2 overflow-y-auto p-3" aria-live="polite">{grouped.map((event) => <li key={event.id} className="rounded-md bg-slate-50 p-2 text-sm"><span className="font-medium capitalize">{event.type}</span><p>{event.title}</p><time className="text-xs text-slate-500">{new Date(event.timestamp).toLocaleTimeString()}</time></li>)}{!grouped.length && <li className="text-sm text-slate-500">Waiting for new events…</li>}</ul></aside>;
}
