'use client';

import Link from 'next/link';
import Image from 'next/image';
import { NotificationCenter } from '@/components/notifications/NotificationCenter';

interface HeaderProps {
  onMenuClick: () => void;
}

export function Header({ onMenuClick }: HeaderProps) {
  return (
    <header
      className="
        sticky top-0 z-30
        flex items-center justify-between
        h-14 sm:h-16
        px-3 sm:px-4 md:px-6
        bg-white border-b border-slate-200
        safe-top
      "
    >
      <div className="flex items-center gap-2 sm:gap-3">
        <button
          type="button"
          aria-label="Open navigation menu"
          onClick={onMenuClick}
          className="
            lg:hidden
            inline-flex items-center justify-center
            min-h-tap min-w-tap
            rounded-md text-slate-700
            hover:bg-slate-100
            focus:outline-none focus:ring-2 focus:ring-brand-500
          "
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            className="h-6 w-6"
            aria-hidden="true"
          >
            <line x1="3" y1="6" x2="21" y2="6" />
            <line x1="3" y1="12" x2="21" y2="12" />
            <line x1="3" y1="18" x2="21" y2="18" />
          </svg>
        </button>
        <Link href="/" className="flex items-center gap-2">
          <Image
            src="/msft-logo.png"
            alt="FSI Insurance"
            width={24}
            height={24}
            priority
            className="h-6 w-6 rounded"
          />
          <span className="text-sm sm:text-base md:text-lg font-semibold text-slate-900">
            FSI Insurance
          </span>
        </Link>
      </div>

      <div className="flex items-center gap-2 sm:gap-3">
        <NotificationCenter />
        <button
          type="button"
          aria-label="Open profile menu"
          className="
            inline-flex items-center justify-center
            h-tap w-tap
            rounded-full bg-brand-100 text-brand-700
            font-semibold
            hover:bg-brand-200
            focus:outline-none focus:ring-2 focus:ring-brand-500
          "
        >
          U
        </button>
      </div>
    </header>
  );
}
