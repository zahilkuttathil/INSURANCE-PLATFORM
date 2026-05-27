'use client';
import { useState } from 'react';
import { Button } from '@/components/ui/Button';
export function ChatWidget() { const [open, setOpen] = useState(false); return <div className="fixed bottom-20 left-3 z-40 md:bottom-6 md:left-6"><button onClick={() => setOpen(!open)} className="rounded-full bg-slate-900 px-4 py-3 font-semibold text-white shadow-lg">Chat</button>{open && <section role="dialog" aria-label="Support chat" className="absolute bottom-16 left-0 w-[min(92vw,22rem)] rounded-xl border bg-white p-4 shadow-xl"><h2 className="font-semibold">Live support</h2><p className="mt-2 text-sm text-slate-600">MCP chat is stubbed for launch. Email support@fsi-insurance.example for urgent help.</p><Button className="mt-3">Start chat</Button></section>}</div>; }
