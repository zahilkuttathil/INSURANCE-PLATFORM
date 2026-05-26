'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { cn } from '@/lib/cn';

interface SidebarProps {
  variant?: 'persistent' | 'drawer';
  onNavigate?: () => void;
}

const links = [
  { href: '/', label: 'Home' },
  { href: '/life-health-underwriting', label: 'Life & Health Underwriting' },
  { href: '/life-health-claims', label: 'Life & Health Claims' },
  { href: '/automotive-claims', label: 'Automotive Claims' },
  { href: '/property-casualty-claims', label: 'Property & Casualty' },
  { href: '/mortgage-underwriting', label: 'Mortgage Underwriting' },
];

export function Sidebar({ variant = 'persistent', onNavigate }: SidebarProps) {
  const pathname = usePathname();

  return (
    <nav
      aria-label="Workbench navigation"
      className={cn(
        'flex h-full w-full flex-col',
        variant === 'drawer' ? 'p-3' : 'p-4',
      )}
    >
      <div className="mb-3 px-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
        Workbenches
      </div>
      <ul className="flex-1 space-y-1 overflow-y-auto">
        {links.map((l) => {
          const active = pathname === l.href;
          return (
            <li key={l.href}>
              <Link
                href={l.href}
                onClick={onNavigate}
                aria-current={active ? 'page' : undefined}
                className={cn(
                  'flex items-center min-h-tap px-3 rounded-md text-sm',
                  'focus:outline-none focus:ring-2 focus:ring-brand-500',
                  active
                    ? 'bg-brand-50 text-brand-700 font-semibold'
                    : 'text-slate-700 hover:bg-slate-100',
                )}
              >
                {l.label}
              </Link>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}
