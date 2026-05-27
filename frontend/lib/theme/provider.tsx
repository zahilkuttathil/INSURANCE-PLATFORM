'use client';

import { ThemeProvider as NextThemeProvider } from 'next-themes';

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  return (
    <NextThemeProvider attribute="class" defaultTheme="system" enableSystem themes={['light', 'dark', 'system', 'high-contrast']} storageKey="fsi-theme">
      {children}
    </NextThemeProvider>
  );
}
