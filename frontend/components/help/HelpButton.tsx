'use client';
import { useState } from 'react';
import { SearchableHelp } from './SearchableHelp';
export function HelpButton() { const [open, setOpen] = useState(false); return <div className="fixed bottom-32 right-3 z-40 md:bottom-24 md:right-6"><button aria-label="Open help center" onClick={() => setOpen(!open)} className="rounded-full bg-brand-600 px-4 py-3 font-semibold text-white shadow-lg">Help</button>{open && <section role="dialog" aria-label="In-product help" className="absolute bottom-16 right-0 w-[min(92vw,26rem)] rounded-xl border bg-white p-4 shadow-xl"><h2 className="mb-3 text-lg font-semibold">How can we help?</h2><SearchableHelp /></section>}</div>; }
