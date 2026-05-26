# FSI Insurance — Frontend

Next.js 14 (App Router) + TypeScript + Tailwind CSS. Mobile-first responsive
workbench shell delivered by the Frontend & Mobile UI Squad for Phase 1.

## Quick start

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev          # http://localhost:3000
npm run build        # production build (Next standalone output)
npm test             # Jest + React Testing Library
npm run lint         # ESLint (next/core-web-vitals)
```

## Project layout

```
frontend/
├── app/                       Next App Router
│   ├── layout.tsx             Root layout, mounts <MainLayout>
│   ├── page.tsx               Persona picker landing page
│   ├── globals.css            Tailwind + 48px tap target base rules
│   └── (workbenches)/         Route group for 5 personas
│       ├── life-health-underwriting/
│       ├── life-health-claims/
│       ├── automotive-claims/
│       ├── property-casualty-claims/
│       └── mortgage-underwriting/
├── components/
│   ├── layout/                Header, Sidebar, BottomNav, MobileDrawer, MainLayout
│   ├── ui/                    Button, Input, Card, Modal, Table, Tabs, Badge, Skeleton, Avatar, Toast
│   └── workbench/             ClaimList, ClaimDetail, ChatPanel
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
