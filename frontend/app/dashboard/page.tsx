'use client';
import dynamic from 'next/dynamic';
import { useDashboardKpis } from '@/lib/query/hooks';
import { Card, CardBody, CardHeader, CardTitle } from '@/components/ui/Card';
import { ActivityFeed } from '@/components/feed/ActivityFeed';
import type { DashboardKpis } from '@/lib/api/types';
const DashboardChart = dynamic<{ trend: DashboardKpis['trend'] }>(() => import('./DashboardChart').then((m) => m.DashboardChart), { ssr: false, loading: () => <div className="h-72 rounded-lg bg-slate-100" /> });
const cards = [ ['open_claims', 'Open claims'], ['pending_payments', 'Pending payments'], ['approval_rate_7d', 'Approval rate (7d)'], ['avg_adjudication_hours', 'Avg adjudication time'] ] as const;
export default function DashboardPage() { const { data, isLoading } = useDashboardKpis(); return <section className="h-full overflow-y-auto p-3 sm:p-4 md:p-6"><header className="mb-6"><h1 className="text-2xl font-bold text-slate-900 sm:text-3xl">Insurance Operations Dashboard</h1><p className="text-sm text-slate-600">Real-time Phase 3 claims, payments, adjudication KPIs, and events.</p></header><div className="grid grid-cols-1 gap-6 xl:grid-cols-[1fr_22rem]"><div><div className="grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-4">{cards.map(([key, label]) => <Card key={key}><CardHeader><CardTitle>{label}</CardTitle></CardHeader><CardBody><span className="text-3xl font-bold text-brand-700">{isLoading || !data ? '—' : key === 'approval_rate_7d' ? `${Math.round(data[key] * 100)}%` : key === 'avg_adjudication_hours' ? `${data[key]}h` : data[key]}</span></CardBody></Card>)}</div><Card className="mt-6"><CardHeader><CardTitle>7-day claim trend</CardTitle></CardHeader><CardBody><DashboardChart trend={data?.trend ?? []} /></CardBody></Card></div><ActivityFeed /></div></section>; }
