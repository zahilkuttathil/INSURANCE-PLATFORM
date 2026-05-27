'use client';
import { useState } from 'react';
import { usePathname } from 'next/navigation';
import { Header } from './Header';
import { Sidebar } from './Sidebar';
import { BottomNav } from './BottomNav';
import { MobileDrawer } from './MobileDrawer';
import { HelpButton } from '@/components/help/HelpButton';
import { ChatWidget } from '@/components/support/ChatWidget';
const marketingRoutes = new Set(['/', '/pricing', '/security', '/changelog']);
export function MainLayout({ children }: { children: React.ReactNode }) {
  const [drawerOpen, setDrawerOpen] = useState(false);
  const pathname = usePathname();
  if (marketingRoutes.has(pathname)) return <div className="min-h-full bg-white text-slate-900">{children}<HelpButton /></div>;
  return <div className="flex h-full w-full flex-col bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100"><a href="#main-content" className="sr-only focus:not-sr-only focus:fixed focus:left-3 focus:top-3 focus:z-50 focus:rounded-md focus:bg-white focus:px-4 focus:py-2 focus:text-brand-700 focus:ring-2 focus:ring-brand-500">Skip to content</a><Header onMenuClick={() => setDrawerOpen(true)} /><MobileDrawer open={drawerOpen} onClose={() => setDrawerOpen(false)}><Sidebar variant="drawer" onNavigate={() => setDrawerOpen(false)} /></MobileDrawer><div className="flex min-h-0 flex-1"><aside className="hidden w-64 flex-shrink-0 border-r border-slate-200 bg-white lg:flex xl:w-72"><Sidebar variant="persistent" /></aside><main className="min-w-0 flex-1 overflow-hidden pb-16 md:pb-0" id="main-content" role="main" tabIndex={-1}>{children}</main></div><BottomNav /><HelpButton /><ChatWidget /></div>;
}
