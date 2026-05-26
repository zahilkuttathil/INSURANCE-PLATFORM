'use client';
import { useEffect } from 'react';
import { usePathname, useRouter } from 'next/navigation';
import { useAuth } from '@/lib/auth/context';
export default function LobsLayout({ children }: { children: React.ReactNode }) { const auth = useAuth(); const router = useRouter(); const pathname = usePathname(); useEffect(() => { if (!auth.isAuthenticated && process.env.NEXT_PUBLIC_USE_MSW !== 'true') router.replace(`/login?next=${encodeURIComponent(pathname)}`); }, [auth.isAuthenticated, pathname, router]); return <>{children}</>; }
