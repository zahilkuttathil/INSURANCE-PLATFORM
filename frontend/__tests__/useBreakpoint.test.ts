import { renderHook, act } from '@testing-library/react';
import { useBreakpoint } from '@/hooks/useBreakpoint';

type Listener = (e: MediaQueryListEvent) => void;

interface FakeMQL {
  matches: boolean;
  media: string;
  addEventListener: (e: 'change', cb: Listener) => void;
  removeEventListener: (e: 'change', cb: Listener) => void;
}

function installMatchMedia(width: number) {
  const map = new Map<string, FakeMQL>();

  (window as unknown as { matchMedia: (q: string) => FakeMQL }).matchMedia = (q: string) => {
    let mql = map.get(q);
    if (!mql) {
      const m = /min-width:\s*(\d+)px/.exec(q);
      const min = m ? Number(m[1]) : 0;
      mql = {
        matches: width >= min,
        media: q,
        addEventListener: () => undefined,
        removeEventListener: () => undefined,
      };
      map.set(q, mql);
    }
    return mql;
  };
}

describe('useBreakpoint', () => {
  it('returns "mobile" below 768px', () => {
    installMatchMedia(500);
    const { result } = renderHook(() => useBreakpoint());
    act(() => undefined);
    expect(result.current).toBe('mobile');
  });

  it('returns "tablet" between 768 and 1023px', () => {
    installMatchMedia(900);
    const { result } = renderHook(() => useBreakpoint());
    act(() => undefined);
    expect(result.current).toBe('tablet');
  });

  it('returns "desktop" at 1024px+', () => {
    installMatchMedia(1280);
    const { result } = renderHook(() => useBreakpoint());
    act(() => undefined);
    expect(result.current).toBe('desktop');
  });
});
