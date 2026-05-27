'use client';
import { useMemo, useState } from 'react';
import { searchHelp } from '@/lib/help/center';
export function SearchableHelp() { const [query, setQuery] = useState(''); const results = useMemo(() => searchHelp(query), [query]); return <div className="space-y-3"><input aria-label="Search help" placeholder="Search help articles" value={query} onChange={(e) => setQuery(e.target.value)} className="w-full rounded-md border px-3" /><ul className="max-h-96 space-y-2 overflow-y-auto">{results.map((article) => <li key={article.slug} className="rounded-md border p-3"><b>{article.title}</b><p className="text-sm text-slate-600">{article.excerpt}</p><span className="text-xs uppercase text-brand-700">{article.category}</span></li>)}</ul></div>; }
