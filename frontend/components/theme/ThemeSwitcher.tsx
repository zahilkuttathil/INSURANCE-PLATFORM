'use client';

import { useEffect, useState } from 'react';
import { useTheme } from 'next-themes';

const themes = [
  { value: 'system', label: 'Auto' },
  { value: 'light', label: 'Light' },
  { value: 'dark', label: 'Dark' },
  { value: 'high-contrast', label: 'High contrast' },
];

export function ThemeSwitcher() {
  const { theme, setTheme } = useTheme();
  const [mounted, setMounted] = useState(false);
  useEffect(() => setMounted(true), []);
  return (
    <label className="text-xs font-medium text-slate-700 dark:text-slate-200">
      <span className="sr-only">Theme</span>
      <select aria-label="Theme" value={mounted ? theme ?? 'system' : 'system'} onChange={(event) => setTheme(event.target.value)} className="h-10 rounded-md border border-slate-300 bg-white px-2 text-sm text-slate-900 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand-500 dark:border-slate-600 dark:bg-slate-900 dark:text-white">
        {themes.map((item) => <option key={item.value} value={item.value}>{item.label}</option>)}
      </select>
    </label>
  );
}
