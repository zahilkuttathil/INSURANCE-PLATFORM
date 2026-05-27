'use client';
import { ChangeEvent, DragEvent, useRef, useState } from 'react';

type UploadState = 'queued' | 'uploading' | 'done' | 'error';
interface UploadItem { name: string; progress: number; state: UploadState; }
interface PresignResponse { uploadUrl: string; documentId?: string; headers?: Record<string, string>; }
const allowed = ['application/pdf', 'image/png', 'image/jpeg', 'text/plain'];
const large = 10 * 1024 * 1024;
async function presign(claimId: string, file: File): Promise<PresignResponse> { const res = await fetch(`/api/claims/${claimId}/documents/presign`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ filename: file.name, content_type: file.type, size: file.size }) }); if (!res.ok) throw new Error('presign failed'); return res.json() as Promise<PresignResponse>; }
async function putFile(file: File, target: PresignResponse, onProgress: (pct: number) => void): Promise<void> {
  const headers = target.headers ?? {};
  if (file.size > large) {
    const chunks = Math.ceil(file.size / large);
    for (let i = 0; i < chunks; i++) { const start = i * large; const end = Math.min(file.size, start + large); await fetch(target.uploadUrl, { method: 'PUT', headers: { ...headers, 'Content-Range': `bytes ${start}-${end - 1}/${file.size}` }, body: file.slice(start, end) }); onProgress(Math.round((end / file.size) * 100)); }
    return;
  }
  await fetch(target.uploadUrl, { method: 'PUT', headers, body: file }); onProgress(100);
}
export function UploadZone({ claimId, onUploaded }: { claimId: string; onUploaded?: () => void }) {
  const [items, setItems] = useState<UploadItem[]>([]);
  const input = useRef<HTMLInputElement>(null);
  const upload = async (files: File[]) => {
    for (const file of files) {
      if (!allowed.includes(file.type)) { setItems((prev) => [...prev, { name: file.name, progress: 0, state: 'error' }]); continue; }
      setItems((prev) => [...prev, { name: file.name, progress: 0, state: 'queued' }]);
      try { const target = await presign(claimId, file); setItems((prev) => prev.map((i) => i.name === file.name ? { ...i, state: 'uploading' } : i)); await putFile(file, target, (progress) => setItems((prev) => prev.map((i) => i.name === file.name ? { ...i, progress } : i))); setItems((prev) => prev.map((i) => i.name === file.name ? { ...i, state: 'done', progress: 100 } : i)); onUploaded?.(); } catch { setItems((prev) => prev.map((i) => i.name === file.name ? { ...i, state: 'error' } : i)); }
    }
  };
  const pick = (event: ChangeEvent<HTMLInputElement>) => void upload(Array.from(event.target.files ?? []));
  const drop = (event: DragEvent<HTMLDivElement>) => { event.preventDefault(); void upload(Array.from(event.dataTransfer.files)); };
  return <section><div role="button" tabIndex={0} onClick={() => input.current?.click()} onKeyDown={(e) => { if (e.key === 'Enter') input.current?.click(); }} onDragOver={(e) => e.preventDefault()} onDrop={drop} className="cursor-pointer rounded-xl border-2 border-dashed border-brand-200 bg-brand-50 p-6 text-center focus:outline-none focus:ring-2 focus:ring-brand-500"><input ref={input} type="file" multiple className="sr-only" onChange={pick} accept={allowed.join(',')} /><p className="font-semibold text-brand-900">Drop documents here or tap to upload</p><p className="text-sm text-slate-600">PDF, PNG, JPG, TXT. Files over 10MB resume by chunk.</p></div><ul className="mt-3 space-y-2">{items.map((item) => <li key={item.name} className="rounded-md border p-3 text-sm"><div className="flex justify-between"><span>{item.name}</span><span>{item.state}</span></div><div className="mt-2 h-2 overflow-hidden rounded bg-slate-100"><div className="h-full bg-brand-600" style={{ width: `${item.progress}%` }} /></div></li>)}</ul></section>;
}
