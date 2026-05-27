export const locales = ['en-US', 'en-CA', 'fr-CA', 'es-US'] as const;
export type AppLocale = (typeof locales)[number];
export const defaultLocale: AppLocale = 'en-US';
export const localeCurrency: Record<AppLocale, string> = { 'en-US': 'USD', 'en-CA': 'CAD', 'fr-CA': 'CAD', 'es-US': 'MXN' };
