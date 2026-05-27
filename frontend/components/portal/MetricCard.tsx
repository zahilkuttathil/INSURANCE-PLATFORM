import { Card } from '@/components/ui/Card';
export function MetricCard({ label, value, detail }: { label: string; value: string; detail: string }) {
  return <Card><p className="text-sm text-slate-500">{label}</p><p className="mt-2 text-2xl font-bold text-slate-950">{value}</p><p className="mt-1 text-sm text-slate-600">{detail}</p></Card>;
}
