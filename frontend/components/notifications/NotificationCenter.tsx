'use client';
import { useEffect, useState } from 'react';
import { notificationManager, type AppNotification } from '@/lib/notifications/manager';
import { setupPushNotifications } from '@/lib/notifications/push';
export function NotificationCenter() {
  const [open, setOpen] = useState(false); const [items, setItems] = useState<AppNotification[]>([]);
  useEffect(() => notificationManager.subscribe(setItems), []);
  const unread = items.filter((item) => !item.read).length;
  return <div className="relative"><button type="button" aria-label="Notifications" onClick={() => { setOpen((v) => !v); notificationManager.markAllRead(); }} className="relative inline-flex min-h-tap min-w-tap items-center justify-center rounded-md text-slate-700 hover:bg-slate-100 focus:outline-none focus:ring-2 focus:ring-brand-500">🔔{unread > 0 && <span className="absolute right-1 top-1 rounded-full bg-red-600 px-1.5 text-xs text-white">{unread}</span>}</button>{open && <section className="fixed inset-x-0 bottom-0 z-50 max-h-[70vh] rounded-t-2xl border bg-white p-3 shadow-xl md:absolute md:bottom-auto md:right-0 md:top-12 md:w-80 md:rounded-lg" role="dialog" aria-label="Notification center"><div className="mb-2 flex justify-between"><h2 className="font-semibold">Notifications</h2><button type="button" className="text-sm text-brand-700" onClick={() => void setupPushNotifications()}>Enable push</button></div><ul className="space-y-2 overflow-y-auto">{items.map((item) => <li key={item.id} className="rounded-md bg-slate-50 p-2 text-sm"><span className="rounded-full bg-brand-50 px-2 py-0.5 text-xs font-semibold capitalize text-brand-700">{item.category}</span><b className="mt-1 block">{item.title}</b><p>{item.body}</p></li>)}{!items.length && <li className="text-sm text-slate-500">No notifications yet.</li>}</ul></section>}</div>;
}
