import { NextResponse } from 'next/server';
import { usageSummary } from '@/components/portal/portal-data';
export function GET() { return NextResponse.json(usageSummary); }
