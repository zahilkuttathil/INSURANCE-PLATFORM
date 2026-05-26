'use client';

import { useMediaQuery } from './useMediaQuery';

export type Breakpoint = 'mobile' | 'tablet' | 'desktop';

/**
 * Returns the active breakpoint based on Tailwind's md/lg cutoffs:
 *   <768px  → 'mobile'
 *   <1024px → 'tablet'
 *   ≥1024px → 'desktop'
 */
export function useBreakpoint(): Breakpoint {
  const isMd = useMediaQuery('(min-width: 768px)');
  const isLg = useMediaQuery('(min-width: 1024px)');
  if (isLg) return 'desktop';
  if (isMd) return 'tablet';
  return 'mobile';
}
