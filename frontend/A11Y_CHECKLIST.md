# Accessibility Checklist

Phase 4 targets WCAG AA across the product and AAA-quality affordances on demo, dashboard, and claim review flows.

## Implemented

- Skip-to-content link targets `#main-content` in `MainLayout`.
- Custom `:focus-visible` rings use CSS variables and remain visible in dark/high-contrast modes.
- Route-level `app/error.tsx` and `SectionErrorBoundary` provide recoverable fallbacks.
- `aria-live="polite"` is used for toasts, activity feed, narration, refresh status, and shortcut updates.
- Keyboard shortcuts: `/` focus search, `g d` dashboard, `g l` LOBs, `?` shortcut modal.
- Locale and theme switchers are labeled controls in the Header.
- Touch targets remain 48px minimum; mobile lists include pull-to-refresh and haptic feedback.
- Cookie consent prevents analytics until a user decision and respects Do Not Track.

## AAA push goals

- Contrast: high-contrast theme provides forced foreground/background and border clarity.
- Motion: demo theater can be paused, skipped, or restarted; narration voice is opt-in.
- Error prevention: optimistic mutations revert on API failure and announce a toast.
- No PII in analytics events; only event type, name, route, and safe metadata are sent.

## Verification

- Run `npm run lint` for `jsx-a11y` coverage.
- Run `npm test` for component accessibility smoke coverage.
- Run `npm run build && npm start`, then Lighthouse using `lighthouse.json`; top routes should have 0 critical/serious axe issues.
