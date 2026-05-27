'use client';

import { createContext, useContext, useMemo, useState } from 'react';
import enUS from '@/locales/en-US/common.json';
import enCA from '@/locales/en-CA/common.json';
import frCA from '@/locales/fr-CA/common.json';
import esUS from '@/locales/es-US/common.json';
import { type AppLocale, defaultLocale, localeCurrency } from './config';

const messages = { 'en-US': enUS, 'en-CA': enCA, 'fr-CA': frCA, 'es-US': esUS } as const;

type I18nContextValue = {
  locale: AppLocale;
  setLocale: (locale: AppLocale) => void;
  t: (key: keyof typeof enUS) => string;
  formatCurrency: (value: number) => string;
  formatDate: (value: Date | string | number) => string;
};

const I18nContext = createContext<I18nContextValue | null>(null);

function initialLocale(): AppLocale {
  if (typeof window === 'undefined') return defaultLocale;
  const stored = window.localStorage.getItem('fsi-locale') as AppLocale | null;
  return stored && stored in messages ? stored : defaultLocale;
}

export function I18nProvider({ children }: { children: React.ReactNode }) {
  const [locale, setLocaleState] = useState<AppLocale>(initialLocale);
  const value = useMemo<I18nContextValue>(() => ({
    locale,
    setLocale: (next) => { setLocaleState(next); window.localStorage.setItem('fsi-locale', next); document.documentElement.lang = next; },
    t: (key) => messages[locale][key] ?? messages[defaultLocale][key],
    formatCurrency: (amount) => new Intl.NumberFormat(locale, { style: 'currency', currency: localeCurrency[locale] }).format(amount),
    formatDate: (date) => new Intl.DateTimeFormat(locale, { dateStyle: 'medium' }).format(new Date(date)),
  }), [locale]);

  return <I18nContext.Provider value={value}>{children}</I18nContext.Provider>;
}

export function useAppI18n() {
  const context = useContext(I18nContext);
  return context ?? {
    locale: defaultLocale,
    setLocale: () => undefined,
    t: (key: keyof typeof enUS) => messages[defaultLocale][key],
    formatCurrency: (amount: number) => new Intl.NumberFormat(defaultLocale, { style: 'currency', currency: localeCurrency[defaultLocale] }).format(amount),
    formatDate: (date: Date | string | number) => new Intl.DateTimeFormat(defaultLocale, { dateStyle: 'medium' }).format(new Date(date)),
  };
}
