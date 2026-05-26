'use client';
import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/lib/auth/context';
export default function LogoutPage() { const auth = useAuth(); const router = useRouter(); useEffect(() => { auth.logout(); router.replace('/login'); }, [auth, router]); return <p className="p-4">Signing out…</p>; }
