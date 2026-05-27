import type { ClaimDocument } from '@/lib/api/types';
function icon(type: string) { if (type.includes('pdf')) return '📄'; if (type.includes('image')) return '🖼️'; return '📎'; }
export function DocumentList({ claimId, documents }: { claimId: string; documents: ClaimDocument[] }) {
  const download = async (doc: ClaimDocument) => { try { const res = await fetch(`/api/claims/${claimId}/documents/${doc.id}/download`); if (res.ok) { const data = await res.json() as { url?: string }; window.location.assign(data.url ?? doc.url); return; } } catch { } window.location.assign(doc.url); };
  if (!documents.length) return <p className="rounded-md border p-3 text-sm text-slate-600">No documents uploaded yet.</p>;
  return <ul className="grid gap-3 sm:grid-cols-2">{documents.map((doc) => <li key={doc.id} className="flex items-center gap-3 rounded-lg border bg-white p-3"><span className="grid h-12 w-12 place-items-center rounded bg-slate-100 text-2xl" aria-hidden="true">{icon(doc.type)}</span><div className="min-w-0 flex-1"><p className="truncate font-medium">{doc.name}</p><p className="text-xs text-slate-500">{doc.type} • {new Date(doc.uploaded_at).toLocaleDateString()}</p></div><button type="button" className="min-h-tap rounded-md px-3 text-sm font-medium text-brand-700" onClick={() => void download(doc)}>Download</button></li>)}</ul>;
}
