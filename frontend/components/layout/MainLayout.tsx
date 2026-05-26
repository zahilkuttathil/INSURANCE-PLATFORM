'use client';

import { useState } from 'react';
import { Header } from './Header';
import { Sidebar } from './Sidebar';
import { BottomNav } from './BottomNav';
import { MobileDrawer } from './MobileDrawer';

export function MainLayout({ children }: { children: React.ReactNode }) {
  const [drawerOpen, setDrawerOpen] = useState(false);

  return (
    <div className="flex h-full w-full flex-col">
      <Header onMenuClick={() => setDrawerOpen(true)} />

      <MobileDrawer open={drawerOpen} onClose={() => setDrawerOpen(false)}>
        <Sidebar variant="drawer" onNavigate={() => setDrawerOpen(false)} />
      </MobileDrawer>

      <div className="flex min-h-0 flex-1">
        <aside
          className="
            hidden lg:flex
            w-64 xl:w-72
            flex-shrink-0
            border-r border-slate-200 bg-white
          "
        >
          <Sidebar variant="persistent" />
        </aside>

        <main
          className="
            flex-1 min-w-0 overflow-hidden
            pb-16 md:pb-0
          "
          role="main"
        >
          {children}
        </main>
      </div>

      <BottomNav />
    </div>
  );
}
