'use client';
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { usageSummary } from './portal-data';
export function UsageChart() {
  return <div className="h-72 w-full" data-testid="usage-chart"><ResponsiveContainer width="100%" height="100%"><AreaChart data={usageSummary.days}><CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="day" /><YAxis /><Tooltip /><Area type="monotone" dataKey="requests" stroke="#1f55f0" fill="#bfdbfe" name="Requests" /><Area type="monotone" dataKey="errors" stroke="#dc2626" fill="#fecaca" name="Errors" /></AreaChart></ResponsiveContainer></div>;
}
