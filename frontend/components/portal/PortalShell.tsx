import Link from 'next/link';
import { Card } from '@/components/ui/Card';
const nav = [['Overview', '/portal'], ['API keys', '/portal/keys'], ['Usage', '/portal/usage'], ['Billing', '/portal/billing'], ['Team', '/portal/team']];
export function PortalShell({ title, description, children }: { title: string; description: string; children: React.ReactNode }) {
  return <div className="min-h-full overflow-y-auto p-4 md:p-6"><div className="mx-auto max-w-7xl space-y-5"><div><p className="text-sm font-semibold uppercase tracking-wide text-brand-700">Customer admin portal</p><h1 className="text-3xl font-bold text-slate-950">{title}</h1><p className="mt-2 max-w-3xl text-slate-600">{description}</p></div><Card className="overflow-x-auto p-2"><nav aria-label="Portal sections" className="flex gap-2">{nav.map(([label, href]) => <Link key={href} href={href} className="rounded-md px-3 py-2 text-sm font-medium text-slate-700 hover:bg-brand-50 hover:text-brand-700">{label}</Link>)}</nav></Card>{children}</div></div>;
}
