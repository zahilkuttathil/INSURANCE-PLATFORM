'use client';
import { FormEvent, useState } from 'react';
import { Button } from '@/components/ui/Button';
import { Input } from '@/components/ui/Input';
import { usePolicyValidation } from '@/lib/query/hooks';
export function PolicyValidateForm() { const [policyId, setPolicyId] = useState('POL-1001'); const [payload, setPayload] = useState('{"amount":1200}'); const validate = usePolicyValidation(); const submit = (e: FormEvent) => { e.preventDefault(); let parsed: unknown; try { parsed = JSON.parse(payload); } catch { parsed = { raw: payload }; } validate.mutate({ policyId, payload: parsed }); }; return <form onSubmit={submit} className="space-y-3"><Input label="Policy ID" value={policyId} onChange={(e) => setPolicyId(e.target.value)} /><label className="block text-sm font-medium text-slate-800">Claim payload<textarea value={payload} onChange={(e) => setPayload(e.target.value)} className="mt-1 min-h-[10rem] w-full rounded-md border px-3 py-2 font-mono text-sm" /></label><Button type="submit">Validate policy</Button>{validate.data && <pre className="overflow-auto rounded-lg bg-slate-900 p-3 text-xs text-white">{JSON.stringify(validate.data, null, 2)}</pre>}</form>; }
