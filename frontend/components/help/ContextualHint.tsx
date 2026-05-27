'use client';
import { useState } from 'react';
export function ContextualHint({ label, children }: { label: string; children: React.ReactNode }) { const [open, setOpen] = useState(false); return <span className="relative inline-flex"><button type="button" aria-label={label} onClick={() => setOpen(!open)} className="ml-2 rounded-full border px-2 text-xs text-brand-700">?</button>{open && <span role="tooltip" className="absolute left-0 top-8 z-20 w-64 rounded-md border bg-white p-3 text-sm shadow-lg">{children}</span>}</span>; }
