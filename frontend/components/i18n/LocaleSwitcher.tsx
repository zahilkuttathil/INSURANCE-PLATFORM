'use client';

import { locales, type AppLocale } from '@/lib/i18n/config';
import { useAppI18n } from '@/lib/i18n/provider';

const labels: Record<AppLocale, string> = { 'en-US': 'English (US)', 'en-CA': 'English (CA)', 'fr-CA': 'Français (CA)', 'es-US': 'Español (US)' };

export function LocaleSwitcher() {
  const { locale, setLocale } = useAppI18n();
  return (
    <label className="text-xs font-medium text-slate-700 dark:text-slate-200">
      <span className="sr-only">Locale</span>
      <select aria-label="Locale" value={locale} onChange={(event) => setLocale(event.target.value as AppLocale)} className="h-10 rounded-md border border-slate-300 bg-white px-2 text-sm text-slate-900 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand-500 dark:border-slate-600 dark:bg-slate-900 dark:text-white">
        {locales.map((item) => <option key={item} value={item}>{labels[item]}</option>)}
      </select>
    </label>
  );
}
