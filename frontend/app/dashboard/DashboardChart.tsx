'use client';
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import type { DashboardKpis } from '@/lib/api/types';
export function DashboardChart({ trend }: { trend: DashboardKpis['trend'] }) { return <div className="h-72 min-h-72"><ResponsiveContainer width="100%" height="100%"><AreaChart data={trend}><CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="day" /><YAxis /><Tooltip /><Area type="monotone" dataKey="claims" stroke="#1f55f0" fill="#bfdbfe" /><Area type="monotone" dataKey="approvals" stroke="#047857" fill="#bbf7d0" /></AreaChart></ResponsiveContainer></div>; }
