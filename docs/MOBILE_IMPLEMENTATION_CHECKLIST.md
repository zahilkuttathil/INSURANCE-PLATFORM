# 📱 MOBILE UI IMPLEMENTATION CHECKLIST

**Quick reference for developers implementing responsive UI**

---

## 🎯 BEFORE YOU CODE

### Required Setup
- [ ] Node.js 18+ installed
- [ ] Next.js 14 with Tailwind CSS 3.4+
- [ ] `@react-hookz/web` for responsive hooks
- [ ] `react-swipeable` for gesture support
- [ ] `react-window` for virtual scrolling (large lists)

### Package Installation
```bash
npm install @react-hookz/web react-swipeable react-window
```

### Tailwind Config
Verify `tailwind.config.js` has all breakpoints:
```js
module.exports = {
  theme: {
    screens: {
      sm: '640px',
      md: '768px',
      lg: '1024px',
      xl: '1280px',
      '2xl': '1536px',
    },
  },
}
```

---

## 📱 COMPONENT CHECKLIST

### ✅ Every Component Must Have

- [ ] **Mobile-first approach** — Design smallest first, enhance upward
- [ ] **Touch-friendly buttons** — ≥ 48×48px tap targets
- [ ] **Responsive spacing** — Use `gap-2 sm:gap-4 md:gap-6`
- [ ] **Flexible layout** — `flex-col md:flex-row` patterns
- [ ] **Readable text** — Larger on small screens: `text-sm sm:text-base`
- [ ] **Accessible** — ARIA labels, semantic HTML
- [ ] **Tested** — Works on phone, tablet, desktop

---

## 🏗️ RESPONSIVE PATTERNS (Copy-Paste Ready)

### 1. Responsive Container
```jsx
<div className="
  w-full
  px-3 sm:px-4 md:px-6
  py-2 sm:py-3 md:py-4
  max-w-6xl mx-auto
">
  {children}
</div>
```

### 2. Responsive Grid
```jsx
<div className="
  grid
  grid-cols-1 gap-2 sm:gap-3
  sm:grid-cols-2
  md:grid-cols-2 md:gap-4
  lg:grid-cols-3
  xl:grid-cols-4
">
  {items.map(item => <Card key={item.id} item={item} />)}
</div>
```

### 3. Responsive Flex (Stack on mobile, Row on desktop)
```jsx
<div className="
  flex flex-col
  sm:flex-row
  gap-2 sm:gap-4
">
  <div className="flex-1">{content1}</div>
  <div className="flex-1">{content2}</div>
</div>
```

### 4. Responsive Sidebar
```jsx
<div className="flex flex-col md:flex-row gap-4">
  {/* Sidebar: Full width on mobile, fixed width on tablet+ */}
  <aside className="
    w-full
    md:w-64 md:flex-shrink-0
  ">
    <Sidebar />
  </aside>
  
  {/* Main: Takes remaining space */}
  <main className="flex-1 min-w-0">
    <Content />
  </main>
</div>
```

### 5. Responsive Modal
```jsx
<div className={`
  fixed inset-0 bg-black/50
  flex items-end md:items-center
  ${open ? 'block' : 'hidden'}
`}>
  <div className="
    w-full md:max-w-2xl md:rounded-lg
    bg-white
    rounded-t-2xl md:rounded-lg
    p-4 sm:p-6
    max-h-[90vh] md:max-h-screen
    overflow-y-auto
  ">
    {children}
  </div>
</div>
```

### 6. Responsive Buttons
```jsx
{/* Stack on mobile, horizontal on tablet+ */}
<div className="flex flex-col sm:flex-row gap-2 sm:gap-3">
  <button className="flex-1 sm:flex-none px-4 py-2 sm:py-2.5">
    Action 1
  </button>
  <button className="flex-1 sm:flex-none px-4 py-2 sm:py-2.5">
    Action 2
  </button>
</div>
```

### 7. Responsive Text Sizes
```jsx
<h1 className="text-2xl sm:text-3xl md:text-4xl font-bold">
  Page Title
</h1>
<p className="text-xs sm:text-sm md:text-base text-gray-600">
  Supporting text
</p>
```

### 8. Responsive Image Grid
```jsx
<div className="
  grid
  grid-cols-1 gap-2
  sm:grid-cols-2 sm:gap-3
  md:grid-cols-3 md:gap-4
">
  {images.map(img => (
    <img
      key={img.id}
      src={img.src}
      alt={img.alt}
      className="w-full aspect-video object-cover rounded"
    />
  ))}
</div>
```

### 9. Responsive Table (Card view on mobile)
```jsx
<div className="space-y-3 md:space-y-0">
  {/* Mobile: Card view */}
  <div className="md:hidden space-y-2">
    {data.map(row => (
      <div key={row.id} className="border rounded p-3 space-y-1">
        <div className="flex justify-between">
          <span className="font-semibold">{row.name}</span>
          <span>{row.value}</span>
        </div>
      </div>
    ))}
  </div>
  
  {/* Desktop: Table view */}
  <div className="hidden md:block overflow-x-auto">
    <table className="w-full">
      <thead>
        <tr className="border-b">
          <th className="px-4 py-2 text-left">Name</th>
          <th className="px-4 py-2 text-right">Value</th>
        </tr>
      </thead>
      <tbody>
        {data.map(row => (
          <tr key={row.id} className="border-b">
            <td className="px-4 py-2">{row.name}</td>
            <td className="px-4 py-2 text-right">{row.value}</td>
          </tr>
        ))}
      </tbody>
    </table>
  </div>
</div>
```

### 10. Responsive Hidden/Shown
```jsx
{/* Show only on mobile */}
<div className="md:hidden">Mobile only</div>

{/* Show only on tablet+ */}
<div className="hidden md:block">Tablet and up</div>

{/* Show only on desktop */}
<div className="hidden lg:block">Desktop only</div>

{/* Hide on mobile, show on tablet+ */}
<div className="hidden sm:block">Visible on tablet+</div>
```

---

## 🎨 MOBILE-FIRST TAILWIND PATTERNS

### Spacing (Responsive margins/padding)
```jsx
className="m-2 sm:m-4 md:m-6"      // Margin
className="p-3 sm:p-4 md:p-6"      // Padding
className="gap-2 sm:gap-4 md:gap-6" // Gap between children
```

### Font Sizes
```jsx
className="text-xs sm:text-sm md:text-base lg:text-lg"
```

### Width
```jsx
className="w-full sm:w-80 md:w-96 lg:w-screen"
```

### Display
```jsx
className="block md:inline-block"  // Change display
className="hidden md:block"         // Hide/show
className="flex flex-col md:flex-row" // Change direction
```

### Alignment
```jsx
className="justify-center md:justify-between" // Flex direction
className="items-start md:items-center"       // Cross axis
```

---

## 🧪 TESTING COMMANDS

### Test with Tailwind
```bash
# Check if classes are generated
npm run build

# Look for your custom classes in:
# .next/static/css/*.css
```

### Test Responsiveness
```bash
# In Chrome DevTools:
# 1. F12 → Toggle device toolbar (Ctrl+Shift+M)
# 2. Select device (iPhone SE, iPad, etc.)
# 3. Test interaction: tap, swipe, pinch

# Or use responsive design mode:
# 1. F12 → Device toolbar
# 2. Edit size: 320, 640, 768, 1024, 1280
```

### Test Performance
```bash
# Lighthouse audit
# 1. F12 → Lighthouse tab
# 2. Run audit (Mobile)
# 3. Target: >90 performance

# Bundle size
npx next build
# Check .next output for bundle sizes
```

---

## ✅ VISUAL CHECKLIST (Before Deploy)

### Mobile Phone (320-480px)
- [ ] All text readable (no horizontal scroll)
- [ ] Buttons are tappable (≥48×48px)
- [ ] Modals are full-screen or bottom-sheet
- [ ] Images fit screen width
- [ ] Forms have large inputs
- [ ] No horizontal scroll
- [ ] Bottom navigation or menu accessible

### Tablet (480-1024px)
- [ ] Two-column layout possible
- [ ] Sidebar visible or drawer accessible
- [ ] Tables show more columns
- [ ] Images are nicely spaced
- [ ] Touch-friendly still

### Desktop (1024px+)
- [ ] Multi-pane layout (sidebar + content + chat)
- [ ] Full tables with all columns
- [ ] Hover states working
- [ ] Mouse-friendly (not just touch)

---

## 🚀 DEPLOYMENT CHECKLIST

### Before Shipping
- [ ] All pages tested at: 320px, 768px, 1024px, 1536px
- [ ] Lighthouse audit ≥ 90 on mobile
- [ ] No console errors
- [ ] Links all work
- [ ] Forms submit properly
- [ ] Images load fast
- [ ] Offline mode works (if PWA)
- [ ] Accessibility audit passed
- [ ] Real device testing (iPhone, Android, iPad)

### Performance Targets
- [ ] Core bundle: < 150KB
- [ ] LCP: < 2.5s (on 3G)
- [ ] FCP: < 1.5s (on 3G)
- [ ] CLS: < 0.1
- [ ] TTI: < 3.5s (on 3G)

---

## 🔍 DEBUG COMMON ISSUES

### Issue: Buttons too small
```jsx
// ❌ Wrong
<button className="px-1 py-1">Click</button>

// ✅ Correct
<button className="px-3 py-2 sm:px-4 sm:py-2.5">Click</button>
```

### Issue: Text too small on mobile
```jsx
// ❌ Wrong
<p className="text-xs">Content</p>

// ✅ Correct
<p className="text-sm sm:text-base">Content</p>
```

### Issue: Sidebar overlaps content on mobile
```jsx
// ❌ Wrong
<div className="flex">
  <aside className="w-64">Sidebar</aside>
  <main>Content</main>
</div>

// ✅ Correct
<div className="flex flex-col md:flex-row">
  <aside className="w-full md:w-64 flex-shrink-0">Sidebar</aside>
  <main className="flex-1">Content</main>
</div>
```

### Issue: Horizontal scrolling on mobile
```jsx
// ❌ Wrong
<div className="flex">
  <div className="w-96">Item 1</div>
  <div className="w-96">Item 2</div>
</div>

// ✅ Correct
<div className="flex flex-col md:flex-row gap-4">
  <div className="w-full md:w-96">Item 1</div>
  <div className="w-full md:w-96">Item 2</div>
</div>
```

### Issue: Modal extends beyond viewport
```jsx
// ❌ Wrong
<div className="p-8 space-y-8">
  <h1 className="text-4xl">Title</h1>
  {/* Content */}
</div>

// ✅ Correct
<div className="p-4 sm:p-6 md:p-8 space-y-4 sm:space-y-6">
  <h1 className="text-2xl sm:text-3xl md:text-4xl">Title</h1>
  {/* Content */}
</div>
```

---

## 📚 USEFUL RESOURCES

### DevTools
- Chrome: F12 → Device toolbar (Ctrl+Shift+M)
- Firefox: F12 → Responsive design mode
- Safari: Cmd+Option+U → Responsive design mode

### Testing Tools
- Lighthouse: Built into Chrome DevTools
- BrowserStack: Real device testing
- Responsively App: Desktop responsive testing

### Documentation
- Tailwind CSS: https://tailwindcss.com/docs
- Next.js Image: https://nextjs.org/docs/api-reference/next/image
- React Hooks: https://react.dev/reference/react/hooks

---

## 🎓 QUICK DECISIONS TABLE

| Scenario | Solution |
|----------|----------|
| Sidebar on mobile? | Hide it with `md:hidden`, show drawer on click |
| Two columns on desktop, one on mobile? | `grid grid-cols-1 md:grid-cols-2` |
| Large buttons for touch? | `px-4 py-3 sm:px-3 sm:py-2` |
| Hide on mobile? | `hidden sm:block` |
| Full width on mobile? | `w-full md:w-auto` |
| Responsive text? | `text-sm sm:text-base md:text-lg` |
| Stack on mobile? | `flex flex-col md:flex-row` |
| Center content? | `mx-auto max-w-6xl` |
| Margin between items? | `gap-2 sm:gap-4 md:gap-6` |
| Modal full screen mobile? | `w-full md:max-w-2xl` |

---

## ✨ FINAL TIPS

1. **Test Early & Often** — Check responsive behavior after every component
2. **Mobile First** — Write mobile CSS first, enhance with `md:`, `lg:`
3. **Test on Real Devices** — DevTools are helpful but not perfect
4. **Performance First** — Optimize images, lazy load sections
5. **Accessibility Always** — ARIA labels, semantic HTML, keyboard nav
6. **Consistency** — Follow patterns across all components
7. **Document Patterns** — Save time by reusing responsive patterns

---

**Done! You're ready to build responsive mobile-first UIs. Happy coding! 🚀**
