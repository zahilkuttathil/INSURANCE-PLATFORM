'use client';
import { zodResolver } from '@hookform/resolvers/zod';
import { useForm } from 'react-hook-form';
import { z } from 'zod';
import { Button } from '@/components/ui/Button';
import { Input } from '@/components/ui/Input';
import { useCreateClaim } from '@/lib/query/hooks';

const schema = z.object({
  domain: z.enum(['life_health_underwriting', 'medical_professional', 'automotive', 'property_casualty', 'mortgage_underwriting']),
  policy_id: z.string().min(3, 'Policy is required'),
  claimant_name: z.string().min(2, 'Claimant name is required'),
  claimant_email: z.string().email('Enter a valid email'),
  amount: z.coerce.number().positive('Amount must be greater than zero'),
  summary: z.string().min(10, 'Summary must be at least 10 characters'),
  service_date: z.string().min(1, 'Service date is required'),
});
type FormInput = z.input<typeof schema>;
type FormData = z.output<typeof schema>;

export function ClaimCreateForm() {
  const create = useCreateClaim();
  const { register, handleSubmit, formState: { errors }, reset } = useForm<FormInput, unknown, FormData>({ resolver: zodResolver(schema), defaultValues: { domain: 'medical_professional' } });
  const onSubmit = (data: FormData) => create.mutate(data, { onSuccess: () => reset() });
  const sections = [
    { title: 'Claimant', fields: <><Input label="Name" hint="Legal claimant or member name." {...register('claimant_name')} error={errors.claimant_name?.message} /><Input label="Email" hint="Used for status notifications." {...register('claimant_email')} error={errors.claimant_email?.message} /></> },
    { title: 'Policy', fields: <><Input label="Policy ID" hint="Policy identifier to validate coverage." {...register('policy_id')} error={errors.policy_id?.message} /><label className="block text-sm font-medium text-slate-800 dark:text-slate-200">Domain <span title="Select the insurance line of business for routing." className="ms-1 rounded-full bg-slate-200 px-1 text-xs">?</span><select className="mt-1 min-h-tap w-full rounded-md border px-3 dark:border-slate-600 dark:bg-slate-900" {...register('domain')}><option value="medical_professional">Medical Professional</option><option value="automotive">Automotive</option><option value="property_casualty">Property & Casualty</option><option value="mortgage_underwriting">Mortgage</option><option value="life_health_underwriting">Life & Health UW</option></select></label></> },
    { title: 'Financials', fields: <><Input label="Amount" hint="Submitted amount before policy limits." type="number" {...register('amount')} error={errors.amount?.message} /><Input label="Service date" hint="Date service or loss occurred." type="date" {...register('service_date')} error={errors.service_date?.message} /></> },
    { title: 'Summary', fields: <label className="block text-sm font-medium text-slate-800 dark:text-slate-200">Summary <span title="Include enough detail for triage and adjudication." className="ms-1 rounded-full bg-slate-200 px-1 text-xs">?</span><textarea className="mt-1 min-h-[8rem] w-full rounded-md border px-3 py-2 dark:border-slate-600 dark:bg-slate-900" {...register('summary')} /></label> },
  ];
  return <form onSubmit={handleSubmit(onSubmit)} className="space-y-4"><div className="grid grid-cols-1 gap-3 lg:grid-cols-4">{sections.map((section) => <fieldset key={section.title} className="rounded-lg border bg-white p-4"><legend className="px-1 font-semibold">{section.title}</legend><div className="space-y-3">{section.fields}</div></fieldset>)}</div>{errors.summary && <p className="text-sm text-red-600">{errors.summary.message}</p>}<Button type="submit" disabled={create.isPending}>{create.isPending ? 'Creating…' : 'Create claim'}</Button>{create.isSuccess && <p className="text-sm text-emerald-700">Claim created.</p>}</form>;
}
