import type { Metadata, Viewport } from 'next';
import './globals.css';
import { MainLayout } from '@/components/layout/MainLayout';
import { AppProviders } from '@/lib/query/provider';

export const metadata: Metadata = {
  title: 'FSI Insurance Platform',
  description: 'Mobile-first insurance LOB for underwriting and claims across Life, Health, Auto, P&C and Mortgage.',
  manifest: '/manifest.json',
  applicationName: 'FSI Insurance',
  icons: { icon: [{ url: '/msft-logo.png', type: 'image/png' }, { url: '/icon.png', type: 'image/png' }], apple: [{ url: '/apple-touch-icon.png', type: 'image/png' }], shortcut: '/msft-logo.png' },
  appleWebApp: { capable: true, statusBarStyle: 'default', title: 'FSI Insurance' },
};
export const viewport: Viewport = { width: 'device-width', initialScale: 1, maximumScale: 5, themeColor: '#1f55f0', viewportFit: 'cover' };
export default function RootLayout({ children }: { children: React.ReactNode }) { return <html lang="en" className="h-full" suppressHydrationWarning><body className="h-full"><AppProviders><MainLayout>{children}</MainLayout></AppProviders></body></html>; }
