# 📱 Mobile-First Responsive UI Guide — Insurance FSI Platform v2.0

**Version:** 2.0  
**Focus:** Smart App Experience on Mobile & Tablets  
**Last Updated:** January 15, 2025

---

## EXECUTIVE SUMMARY

The Insurance FSI Platform must work **flawlessly on mobile devices** (phones & tablets) with a smart app experience. This guide ensures responsive, touch-friendly design across all workbenches.

### Key Principles
✅ **Mobile-First:** Design for small screens first, enhance for desktop  
✅ **Touch-Optimized:** 48px minimum tap targets, gesture support  
✅ **Adaptive Layouts:** Automatic adjustment for screen size & orientation  
✅ **Offline Capable:** Works on slow/no connection  
✅ **Fast:** <150KB core bundle, <3sec load time on 3G  

---

## SCREEN SIZE TARGETS

### Device Categories

| Category | Screen Width | Examples | Priority |
|----------|------------|----------|----------|
| **Phones** | 320-480px | iPhone SE, older Android | PRIMARY |
| **Large Phones** | 480-640px | iPhone 12-14, Pixel 5 | PRIMARY |
| **Tablets** | 640-1024px | iPad mini, iPad Air | SECONDARY |
| **Desktop** | 1024px+ | MacBook, Windows laptop | TERTIARY |

### Tailwind Breakpoints

```
sm:  640px   → Phone landscape, larger phones
md:  768px   → Tablet portrait
lg:  1024px  → Tablet landscape, small laptop
xl:  1280px  → Desktop
2xl: 1536px  → Large desktop
```

---

## RESPONSIVE LAYOUT PATTERNS

### Pattern 1: Bottom Tab Navigation (Mobile Only)

**Why:** Easier to reach with thumb on mobile phones

**Behavior:**
```
Mobile (≤md):
┌─────────────────────┐
│  [Header/Search]    │
├─────────────────────┤
│                     │
│   Main Content      │
│   (full-width)      │
│                     │
├─────────────────────┤
│ 📥 📋 💬 📊 ⚙️      │  ← Bottom tabs (always visible)
└─────────────────────┘

Tablet (md-lg):
┌───────────────────────────┐
│  [Header]  [Search]       │
├─────────────┬─────────────┤
│             │             │
│   Sidebar   │  Content    │
│  (collapse) │             │
│             │             │
└─────────────┴─────────────┘

Desktop (lg+):
┌──────────────────────────────────────┐
│  [Header] [Search] [Persona]         │
├─────────────┬──────────────┬─────────┤
│             │              │         │
│  Sidebar    │   Content    │  Chat   │
│             │              │         │
└─────────────┴──────────────┴─────────┘
```

**Bottom Tabs (Mobile):**
1. **📥 Inbox** — Claims queue, filtered by status
2. **📋 Current** — Current claim being reviewed
3. **💬 Chat** — RAG copilot for policy questions
4. **📊 Analytics** — Quick stats dashboard
5. **⚙️ Settings** — Account, preferences, logout

**Implementation:**
```jsx
<div className="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 md:hidden">
  <div className="grid grid-cols-5 gap-1 p-2">
    {tabs.map(tab => (
      <button
        key={tab.id}
        onClick={() => navigate(tab.path)}
        className="flex flex-col items-center justify-center py-2 px-1"
      >
        <span className="text-xl">{tab.icon}</span>
        <span className="text-xs mt-1">{tab.label}</span>
      </button>
    ))}
  </div>
</div>
```

---

### Pattern 2: Claims List (Adaptive Grid)

**Desktop (lg+):**
```
┌─────────────────────────────────────────────────────────┐
│ Claim ID │ Status │ Confidence │ Amount │ Submitted     │
├─────────────────────────────────────────────────────────┤
│ CLM-001  │ 🟢     │ 94%        │ $1,050 │ 2h ago        │
│ CLM-002  │ 🟡     │ 62%        │ $2,300 │ 4h ago        │
│ CLM-003  │ 🔴     │ 35%        │ $500   │ 1d ago        │
└─────────────────────────────────────────────────────────┘
```

**Tablet (md-lg):**
```
┌────────────────────────┬────────────────────┐
│ CLM-001 🟢             │ CLM-002 🟡         │
│ 94% • $1,050          │ 62% • $2,300       │
│ 2h ago                │ 4h ago             │
├────────────────────────┼────────────────────┤
│ CLM-003 🔴             │                    │
│ 35% • $500            │                    │
│ 1d ago                │                    │
└────────────────────────┴────────────────────┘
```

**Mobile (≤md):**
```
┌──────────────────┐
│ CLM-001 🟢       │
│ 94% | $1,050     │
│ 2h ago           │
│ [Review] [Approve]
└──────────────────┘
┌──────────────────┐
│ CLM-002 🟡       │
│ 62% | $2,300     │
│ 4h ago           │
│ [Review] [Approve]
└──────────────────┘
```

**Tailwind Implementation:**
```jsx
<div className="
  space-y-2 sm:space-y-0
  sm:grid sm:grid-cols-1
  md:grid-cols-2
  lg:grid-cols-3
  gap-4
">
  {claims.map(claim => (
    <ClaimCard key={claim.id} claim={claim} />
  ))}
</div>
```

---

### Pattern 3: Claim Detail View (Collapsible Sections)

**Mobile Stack:**
```
┌────────────────────────────┐
│ CLM-001 ⭐ 🟢 APPROVED   │ ← Sticky header
├────────────────────────────┤
│ ▶ Claim Information        │
│   • ID: CLM-001            │
│   • Type: Medical Prof.    │
│   • Amount: $1,050         │
├────────────────────────────┤
│ ▶ Patient Information      │
│   • Name: John Doe         │
│   • DOB: 1970-05-15        │
│   • Plan: Standard Plus    │
├────────────────────────────┤
│ ▼ Medical Codes            │
│   • ICD-10: E11.9 (DM)     │
│   • CPT: 99213 (Office)    │
│   • Charges: $1,200        │
├────────────────────────────┤
│ ▼ Policy Context           │
│   • Coverage: ✅ Approved  │
│   • Source: policy.pdf     │
│   • Relevance: 98%         │
├────────────────────────────┤
│ [Approve] [Reject] [Chat]  │
└────────────────────────────┘
```

**Desktop Multi-Pane:**
```
┌─────────────┬──────────────┬─────────────┐
│  Queue      │  Claim       │  Chat/RAG   │
│  ───────    │  ───────     │  ────────   │
│  CLM-001 ✓  │  CLM-001     │  Policy     │
│  CLM-002    │  🟢 APPROVED │  Context:   │
│  CLM-003    │              │  • Coverage │
│  CLM-004    │  Extract:    │  • Limits   │
│             │  • ID        │  • Conds.   │
│             │  • Patient   │             │
│             │  • Codes     │  [Chat Box] │
│             │  • Charges   │             │
│             │              │             │
│             │  Decision:   │             │
│             │  APPROVE     │             │
│             │              │             │
│             │  [A] [R] [C] │             │
└─────────────┴──────────────┴─────────────┘
```

**Accordion Implementation:**
```jsx
<div className="space-y-3">
  {sections.map(section => (
    <Collapsible key={section.id} title={section.title}>
      <div className="p-4 space-y-2">
        {section.items.map(item => (
          <div key={item.id}>
            <span className="font-semibold text-sm">{item.label}</span>
            <span className="text-gray-600">{item.value}</span>
          </div>
        ))}
      </div>
    </Collapsible>
  ))}
</div>
```

---

### Pattern 4: Sidebar Drawer (Mobile Slide-In)

**Mobile (≤md):**
```
Closed:
┌─────────────────────┐
│ ☰ [Search]         │  ← Hamburger menu
├─────────────────────┤
│ Content             │
└─────────────────────┘

Opened (slide-in from left):
┌──────────────┬─────────────┐
│ Sidebar      │ Content     │
│ ────────     │ (dimmed)    │
│ • Dashboard  │             │
│ • Claims     │             │
│ • Reports    │             │
│ • Settings   │             │
└──────────────┴─────────────┘
```

**Desktop (lg+):**
```
┌─────────────┬──────────────────┐
│ Sidebar     │ Content          │
│ (always)    │                  │
└─────────────┴──────────────────┘
```

**Implementation:**
```jsx
import { useState } from 'react';

export function Layout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  
  return (
    <div className="flex h-screen">
      {/* Backdrop (mobile only) */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-black/50 md:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}
      
      {/* Sidebar */}
      <aside className={`
        fixed md:static inset-y-0 left-0 w-64
        transform md:transform-none
        ${sidebarOpen ? 'translate-x-0' : '-translate-x-full'}
        md:translate-x-0 transition-transform
        bg-white border-r border-gray-200
        z-40 md:z-0
      `}>
        {/* Sidebar content */}
      </aside>
      
      {/* Main content */}
      <main className="flex-1 overflow-auto">
        <button
          onClick={() => setSidebarOpen(!sidebarOpen)}
          className="md:hidden p-2"
        >
          ☰
        </button>
        {/* Content */}
      </main>
    </div>
  );
}
```

---

## RESPONSIVE COMPONENT LIBRARY

### 1. Responsive Button

```jsx
// Size: 48px minimum tap target on mobile
<button className="
  px-3 py-2 sm:px-4 sm:py-2.5
  text-xs sm:text-sm md:text-base
  rounded-lg
  transition-colors
">
  Button Text
</button>
```

### 2. Responsive Form Input

```jsx
<input
  type="text"
  className="
    w-full px-3 py-2 sm:px-4 sm:py-3
    text-sm sm:text-base
    border border-gray-300 rounded-lg
    focus:outline-none focus:ring-2
  "
  placeholder="Enter text"
/>
```

### 3. Responsive Card Grid

```jsx
<div className="
  grid
  grid-cols-1     // Mobile: 1 column
  sm:grid-cols-2  // Phone landscape: 2 columns
  md:grid-cols-2  // Tablet portrait: 2 columns
  lg:grid-cols-3  // Tablet landscape: 3 columns
  xl:grid-cols-4  // Desktop: 4 columns
  gap-4 sm:gap-6
">
  {/* Cards */}
</div>
```

### 4. Responsive Modal

```jsx
<div className={`
  fixed inset-0 bg-black/50 flex items-end md:items-center
  ${open ? 'block' : 'hidden'}
`}>
  <div className="
    w-full md:max-w-2xl
    bg-white rounded-t-2xl md:rounded-lg
    p-4 sm:p-6
    max-h-[90vh] overflow-y-auto
  ">
    {/* Modal content */}
  </div>
</div>
```

### 5. Responsive Data Table

```jsx
// Mobile: Card view | Desktop: Table view
export function ResponsiveTable({ data }) {
  return (
    <>
      {/* Mobile: Cards */}
      <div className="md:hidden space-y-3">
        {data.map(row => (
          <div key={row.id} className="border rounded-lg p-3">
            <div className="flex justify-between">
              <span className="font-semibold">{row.name}</span>
              <span className="text-gray-500">{row.status}</span>
            </div>
            <div className="text-sm text-gray-600 mt-1">
              {row.amount} • {row.date}
            </div>
          </div>
        ))}
      </div>
      
      {/* Desktop: Table */}
      <div className="hidden md:block overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr>
              <th>Name</th>
              <th>Status</th>
              <th>Amount</th>
              <th>Date</th>
            </tr>
          </thead>
          <tbody>
            {data.map(row => (
              <tr key={row.id}>
                <td>{row.name}</td>
                <td>{row.status}</td>
                <td>{row.amount}</td>
                <td>{row.date}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
```

---

## TOUCH INTERACTIONS & GESTURES

### Tap Targets (Minimum 48×48px)

```jsx
// ❌ Too small
<button className="px-1 py-1 text-xs">
  Delete
</button>

// ✅ Correct
<button className="px-3 py-2 sm:px-4 sm:py-2.5 text-sm">
  Delete
</button>
```

### Gesture Support

| Gesture | Action | Implementation |
|---------|--------|-----------------|
| **Tap** | Select, open | Standard `onClick` |
| **Swipe Left/Right** | Navigate claims, undo | `react-swipe-events` |
| **Swipe Up/Down** | Collapse/expand sections | `react-swipe-events` |
| **Long Press** | Context menu | `onMouseDown` + timeout |
| **Pinch Zoom** | Zoom images/PDFs | Native browser behavior |
| **Double Tap** | Approve/reject quick action | Custom handler |

**Example: Swipe Navigation**
```jsx
import { useSwipeable } from 'react-swipeable';

export function SwipeableClaims({ claims, currentIndex, setCurrentIndex }) {
  const handlers = useSwipeable({
    onSwipedLeft: () => setCurrentIndex(i => i + 1),
    onSwipedRight: () => setCurrentIndex(i => i - 1),
  });
  
  return (
    <div {...handlers}>
      <ClaimDetail claim={claims[currentIndex]} />
    </div>
  );
}
```

---

## MOBILE PERFORMANCE

### Bundle Size Targets
- **Core UI:** < 150KB
- **Claims workbench:** < 300KB
- **Full app (lazy-loaded):** < 1MB
- **Load time (3G):** < 3 seconds

### Optimization Techniques

1. **Code Splitting**
   ```jsx
   // Load only when needed
   const AdminPanel = dynamic(() => import('./AdminPanel'), {
     loading: () => <div>Loading...</div>
   });
   ```

2. **Image Optimization**
   ```jsx
   import Image from 'next/image';
   
   <Image
     src={imageUrl}
     alt="Claim evidence"
     sizes="(max-width: 640px) 100vw, 640px"
     responsive
   />
   ```

3. **Virtual Scrolling (Large Lists)**
   ```jsx
   import { FixedSizeList } from 'react-window';
   
   <FixedSizeList
     height={600}
     itemCount={10000}
     itemSize={60}
   >
     {Row}
   </FixedSizeList>
   ```

4. **Lazy Load Sections**
   ```jsx
   <Suspense fallback={<Skeleton />}>
     <LazyComponent />
   </Suspense>
   ```

---

## OFFLINE & PWA CAPABILITIES

### Service Worker (Offline Mode)

```jsx
// Register PWA
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('/sw.js');
}

// App shell strategy
// 1. Cache HTML/CSS/JS on first load
// 2. Queue actions while offline
// 3. Sync when reconnected
```

### Offline UI Indicators

```jsx
<div className={`
  fixed top-0 left-0 right-0 p-2
  ${isOnline ? 'hidden' : 'bg-yellow-100 border-b border-yellow-300'}
`}>
  ⚠️ Offline — Changes will sync when reconnected
</div>
```

### Store Actions Locally

```jsx
// Store claim approval in localStorage while offline
function useClaim() {
  const [offline, setOffline] = useState(!navigator.onLine);
  
  const approveClaim = async (claimId) => {
    if (offline) {
      // Queue locally
      const queue = JSON.parse(localStorage.getItem('actionQueue') || '[]');
      queue.push({ action: 'approve', claimId, timestamp: Date.now() });
      localStorage.setItem('actionQueue', JSON.stringify(queue));
    } else {
      // Send to server
      await api.approveClaim(claimId);
    }
  };
  
  useEffect(() => {
    window.addEventListener('online', async () => {
      setOffline(false);
      // Sync queued actions
    });
  }, []);
  
  return { approveClaim, offline };
}
```

---

## ACCESSIBILITY (WCAG 2.1)

### Mobile Accessibility Checklist

- [ ] Touch targets ≥ 48×48px
- [ ] Color contrast ≥ 4.5:1 for text
- [ ] Focus indicators visible on touch
- [ ] ARIA labels for all interactive elements
- [ ] Semantic HTML (button, input, nav)
- [ ] Form labels properly associated
- [ ] Alternative text for images
- [ ] Keyboard navigation working
- [ ] No auto-playing audio/video
- [ ] Proper heading hierarchy

### Screen Reader Support

```jsx
// Good: ARIA labels
<button
  aria-label="Approve claim CLM-001"
  onClick={() => approveClaim()}
>
  ✓
</button>

// Better: Descriptive text visible
<button onClick={() => approveClaim()}>
  Approve Claim
</button>

// Images
<img
  src={image}
  alt="Vehicle damage from front-left angle (auto claim evidence)"
/>
```

---

## RESPONSIVE BREAKPOINT DECISIONS

### When to Use Each Breakpoint

```jsx
// Mobile phones only
className="sm:hidden"

// Phones and landscape
className="md:hidden"

// Tablets and up
className="hidden md:flex"

// Desktop only
className="hidden lg:block"

// Large desktop
className="2xl:block"
```

### Example: Progressive Enhancement

```jsx
export function ClaimsList() {
  return (
    <div>
      {/* Mobile: Bottom sheet */}
      <div className="md:hidden fixed bottom-0 inset-x-0 max-h-96 overflow-y-auto">
        <MobileClaimsList />
      </div>
      
      {/* Tablet: Drawer */}
      <div className="hidden md:block lg:hidden fixed left-0 inset-y-0 w-80 overflow-y-auto">
        <TabletClaimsList />
      </div>
      
      {/* Desktop: Full sidebar */}
      <div className="hidden lg:block absolute left-0 inset-y-0 w-96 overflow-y-auto">
        <DesktopClaimsList />
      </div>
    </div>
  );
}
```

---

## TESTING CHECKLIST (MOBILE)

### Real Device Testing
- [ ] iPhone SE (4.7", small phone)
- [ ] iPhone 14 (6.1", standard phone)
- [ ] iPhone 14 Pro Max (6.7", large phone)
- [ ] iPad Air (10.9", tablet)
- [ ] Android phone (Samsung, Pixel)
- [ ] Android tablet (Samsung Galaxy Tab)

### Simulation Testing
- [ ] Chrome DevTools (all device profiles)
- [ ] Safari on macOS (iPad simulation)
- [ ] Responsive design mode (Firefox)

### Orientation Testing
- [ ] Portrait → Landscape transition
- [ ] Landscape → Portrait transition
- [ ] Orientation lock (if applicable)

### Network Testing
- [ ] Fast 4G (LTE)
- [ ] Slow 3G
- [ ] Offline mode
- [ ] Intermittent connection

### Interaction Testing
- [ ] Touch/tap all buttons
- [ ] Swipe navigation
- [ ] Long press
- [ ] Double tap
- [ ] Pinch zoom
- [ ] Keyboard (if applicable)

### Accessibility Testing
- [ ] VoiceOver (iOS)
- [ ] TalkBack (Android)
- [ ] Magnification (system-level)
- [ ] Reduced motion settings
- [ ] High contrast mode

### Performance Testing
- [ ] Lighthouse audit (>90 performance)
- [ ] Bundle size (< 150KB core)
- [ ] First Contentful Paint (< 1.5s on 3G)
- [ ] Largest Contentful Paint (< 2.5s on 3G)
- [ ] Cumulative Layout Shift (< 0.1)
- [ ] Time to Interactive (< 3.5s on 3G)

---

## EXAMPLE: FULLY RESPONSIVE CLAIM WORKBENCH

```jsx
// pages/lh-claims/index.tsx
import { useState } from 'react';
import { useMediaQuery } from '@react-hookz/web';

export default function ClaimsWorkbench() {
  const [selectedClaim, setSelectedClaim] = useState(null);
  const [tab, setTab] = useState('inbox');
  const isMobile = useMediaQuery('(max-width: 640px)');
  const isTablet = useMediaQuery('(max-width: 1024px)');
  
  return (
    <div className="flex flex-col h-screen bg-gray-50">
      {/* Header */}
      <header className="sticky top-0 bg-white border-b border-gray-200 p-3 sm:p-4">
        <div className="flex items-center justify-between">
          <h1 className="text-lg sm:text-xl font-bold">L&H Claims</h1>
          <input
            type="search"
            placeholder="Search claims..."
            className="flex-1 mx-2 sm:mx-4 px-3 py-2 text-sm border rounded-lg"
          />
        </div>
      </header>
      
      {/* Main content area */}
      <main className="flex-1 overflow-hidden flex flex-col md:flex-row gap-0 md:gap-4 p-0 md:p-4">
        {/* Sidebar (hidden on mobile, shown on tablet+) */}
        <aside className={`
          hidden md:flex md:flex-col
          w-full md:w-64 lg:w-80
          border border-gray-200 rounded-lg
          bg-white overflow-y-auto
        `}>
          <ClaimsQueue claims={claims} onSelect={setSelectedClaim} />
        </aside>
        
        {/* Claim detail (full width on mobile, flex on tablet+) */}
        <section className="
          flex-1 min-w-0
          flex flex-col
          bg-white rounded-lg
          border border-gray-200 md:border-0
        ">
          {selectedClaim ? (
            <ClaimDetail claim={selectedClaim} />
          ) : (
            <div className="flex items-center justify-center h-full text-gray-500">
              Select a claim to view details
            </div>
          )}
        </section>
        
        {/* Chat panel (hidden on mobile, shown on desktop) */}
        <aside className="
          hidden lg:flex lg:flex-col
          w-96
          bg-white rounded-lg border border-gray-200
          overflow-y-auto
        ">
          <ChatPanel claim={selectedClaim} />
        </aside>
      </main>
      
      {/* Mobile bottom tabs */}
      <nav className="md:hidden fixed bottom-0 inset-x-0 bg-white border-t border-gray-200">
        <div className="grid grid-cols-5 gap-1 p-2">
          {[
            { id: 'inbox', icon: '📥', label: 'Inbox' },
            { id: 'current', icon: '📋', label: 'Current' },
            { id: 'chat', icon: '💬', label: 'Chat' },
            { id: 'stats', icon: '📊', label: 'Stats' },
            { id: 'settings', icon: '⚙️', label: 'Settings' },
          ].map(t => (
            <button
              key={t.id}
              onClick={() => setTab(t.id)}
              className={`
                flex flex-col items-center justify-center py-2 px-1
                ${tab === t.id ? 'text-blue-600' : 'text-gray-500'}
              `}
            >
              <span className="text-xl">{t.icon}</span>
              <span className="text-xs mt-1">{t.label}</span>
            </button>
          ))}
        </div>
      </nav>
      
      {/* Add padding for mobile bottom tabs */}
      <div className="h-20 md:h-0" />
    </div>
  );
}
```

---

## DEPLOYMENT CHECKLIST

- [ ] All components tested at all breakpoints
- [ ] Lighthouse audit passing (>90 performance)
- [ ] Mobile PWA ready (manifest.json, icons)
- [ ] Offline mode working
- [ ] Accessibility testing passed
- [ ] Real device testing completed
- [ ] Performance budgets met
- [ ] Analytics tracking implemented
- [ ] Error tracking set up (Sentry)
- [ ] Documentation updated

---

**This is production-ready guidance. Every component should follow these patterns.**
