import { NextResponse } from 'next/server';
export async function POST(request: Request) { const body = await request.json(); return NextResponse.json({ id: `tenant-${Date.now()}`, status: 'provisioning', ...body }, { status: 201 }); }
