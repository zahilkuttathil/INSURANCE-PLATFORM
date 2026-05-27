# FSI Insurance — Frontend

Next.js 14 (App Router) + TypeScript + Tailwind CSS. Mobile-first responsive
LOB shell delivered by the Frontend & Mobile UI Squad for Phase 1.

## Quick start

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev          # http://localhost:3000
npm run build        # production build (Next standalone output)
npm test             # Jest + React Testing Library
npm run e2e          # Playwright chromium/webkit matrix
npm run lint         # ESLint (next/core-web-vitals + jsx-a11y)
```

## Project layout

```
frontend/
├── app/                       Next App Router
│   ├── layout.tsx             Root layout, mounts <MainLayout>
│   ├── page.tsx               Persona picker landing page
│   ├── globals.css            Tailwind + 48px tap target base rules
│   └── (LOBs)/         Route group for 5 personas
│       ├── life-health-underwriting/
│       ├── life-health-claims/
│       ├── automotive-claims/
│       ├── property-casualty-claims/
│       └── mortgage-underwriting/
├── components/
│   ├── layout/                Header, Sidebar, BottomNav, MobileDrawer, MainLayout
│   ├── ui/                    Button, Input, Card, Modal, Table, Tabs, Badge, Skeleton, Avatar, Toast
│   └── LOB/             ClaimList, ClaimDetail, ChatPanel
├── hooks/                     useMediaQuery, useBreakpoint, useSwipe, useLocalStorage
├── lib/                       api.ts, auth.ts, cn.ts, types/
├── public/                    manifest.json, service-worker.js, icons/
├── __tests__/                 Jest tests (Button, BottomNav, MainLayout, Modal, useBreakpoint)
├── Dockerfile                 Multi-stage, non-root, port 3000
├── tailwind.config.ts         Insurance theme + breakpoints
└── next.config.js             standalone output for Docker
```

## Responsive layout strategy

| Viewport     | Layout                                                        |
| ------------ | ------------------------------------------------------------- |
| < 768px      | 1-pane: bottom nav (5 tabs), drawer-based menu, FAB chat      |
| 768–1023px   | 2-pane: list + detail, drawer sidebar                         |
| ≥ 1024px     | 3-pane: persistent sidebar + list/detail + right-rail chat    |

All interactive elements use `min-h-tap` / `min-w-tap` (48×48px) to satisfy the
mobile-first tap-target requirement. Tailwind breakpoints follow the spec:
`sm:640, md:768, lg:1024, xl:1280, 2xl:1536`.

## Phase 4 quality & demo

- Demo theater: `/demo` is a guided, pauseable executive flow with 5 scenarios, timeline controls, narration cards, TTS toggle, and spotlight highlights. See `DEMO_PLAYBOOK.md`.
- Internationalization: locale files live under `locales/<locale>/common.json` for `en-US`, `en-CA`, `fr-CA`, and `es-US`; the Header locale switcher updates rendered labels and Intl number/date formatting.
- Theming: `next-themes` powers light, dark, auto, and high-contrast modes. Color tokens are CSS variables in `app/globals.css`; the Header theme switcher persists the selected mode.
- Accessibility: MainLayout includes skip-to-content, custom focus-visible rings, polite live regions, route/section error fallbacks, and keyboard shortcuts (`/`, `g d`, `g l`, `?`).
- Mobile polish: claim lists support pull-to-refresh, key actions trigger haptics where supported, and the PWA install prompt appears on compatible browsers.
- Analytics: `lib/analytics/client.ts` emits privacy-conscious page/action/error events only after cookie consent and respects Do Not Track.
- E2E: run `npm run e2e` or `npx playwright test --reporter=list`; MSW is enabled for no-live-backend runs.

## API contract

`lib/api.ts` is a typed fetch wrapper that:

- prefixes requests with `NEXT_PUBLIC_API_BASE_URL` (defaults to `/api`),
- attaches the JWT from `lib/auth.ts` (localStorage),
- throws `ApiError` on non-2xx responses.

Shared types in `lib/types/` mirror backend Pydantic models (snake_case fields).

## PWA

`public/manifest.json` + `public/service-worker.js` provide an offline app
shell. The service worker is shipped as-is; registration happens in the host
page (left to Phase 2).

## Docker

```bash
docker build -t fsi-frontend ./frontend
docker run --rm -p 3000:3000 -e NEXT_PUBLIC_API_BASE_URL=/api fsi-frontend
```

The image runs as a non-root user on port 3000 using Next's `standalone` output.

## Phase 5 launch features

- Customer portal: `/portal`, `/portal/keys`, `/portal/usage`, `/portal/billing`, `/portal/team`.
- Tenant onboarding wizard: `/onboarding`.
- Help center, contextual hints, support tickets, and chat fallback.
- Public marketing routes: `/`, `/pricing`, `/security`, `/changelog`.
- Lighthouse automation: `node scripts/lighthouse-ci.js`.
