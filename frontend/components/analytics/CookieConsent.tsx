'use client';

import { useEffect, useState } from 'react';
import { Button } from '@/components/ui/Button';
import { getAnalyticsConsent, setAnalyticsConsent } from '@/lib/analytics/client';
import { useAppI18n } from '@/lib/i18n/provider';

export function CookieConsent() {
  const [visible, setVisible] = useState(false);
  const { t } = useAppI18n();
  useEffect(() => { setVisible(!getAnalyticsConsent() && navigator.doNotTrack !== '1'); }, []);
  if (!visible) return null;
  return (
    <section className="fixed bottom-20 left-3 right-3 z-50 rounded-2xl border border-slate-200 bg-white p-4 shadow-2xl md:bottom-4 md:left-4 md:right-auto md:max-w-md dark:border-slate-700 dark:bg-slate-900" aria-label="Cookie consent">
      <h2 className="font-semibold text-slate-900 dark:text-white">{t('cookieTitle')}</h2>
      <p className="mt-1 text-sm text-slate-600 dark:text-slate-300">{t('cookieBody')}</p>
      <div className="mt-3 flex justify-end gap-2">
        <Button variant="ghost" onClick={() => { setAnalyticsConsent('declined'); setVisible(false); }}>{t('decline')}</Button>
        <Button onClick={() => { setAnalyticsConsent('accepted'); setVisible(false); }}>{t('accept')}</Button>
      </div>
    </section>
  );
}
