# Glass Systems — Implementation Spec for Claude Sonnet

**Project:** PortfolioOS public site (`portfolio-site-management`)  
**Owner:** Mufeez Hanif — **backend-focused software engineer** (NOT a data engineer)  
**Goal:** Replace the current Editorial Studio UI with a dark-first **Glass Systems** theme using **GSAP**, **Spline**, **Framer Motion**, and **Lenis**.  
**Do not edit this plan file** unless updating the spec itself.

---

## 1. Context for the implementer

### What exists today

The public frontend is a React 18 + Vite + Tailwind app under `frontend/`. It uses:

| Layer | Current stack |
|-------|---------------|
| Theme | `theme-brutal` — cream/sage (`#F4F7EF`), frosted `studio-surface` cards, `brutal-grid` overlay |
| Motion | GSAP + ScrollTrigger + SplitText (`frontend/src/lib/gsap.ts`), Framer Motion |
| 3D | Fixed full-page `ExperienceCanvas` (R3F) behind all content — includes a white “Portfolio Studio” card that clashes with the hero name |
| Sections | 12 homepage sections driven by CMS API + `fallbackSite.ts` |
| Scroll | Native scroll + ScrollTrigger progress in `HomePage.tsx` |

### What is wrong (user feedback)

1. Current UI feels dated / not “best” — user dislikes Editorial Studio aesthetic.
2. Background 3D element behind the hero name looks odd (`ExperienceCanvas.tsx` centers a white card on the headline).
3. Copy incorrectly positions the owner as a **data engineer** — must be **backend software engineer** everywhere.

### Target aesthetic: **Glass Systems**

- **Mode:** Dark-first (user confirmed).
- **Inspiration:** Linear (precision), Spline community (hero 3D), Locomotive (scroll choreography).
- **Feel:** Senior backend engineer — credible, modern, animated with intent — not creative-agency fluff.

---

## 2. Architecture change

```
BEFORE:
  PublicLayout
    ├── CanvasPlaceholder → ExperienceCanvas (fixed, full viewport)
    ├── brutal-grid overlay
    └── HomePage sections (cream editorial)

AFTER:
  PublicLayout
    ├── Lenis smooth scroll + ScrollTrigger scrollerProxy
    ├── glass-field CSS background (static mesh, no grid)
    ├── Framer AnimatePresence on route Outlet
    └── HomePage sections (dark glass)
          └── HeroSection only → SplineScene (lazy)
          └── TechStackSection only → TechStackPit (lazy R3F, keep)
```

**Remove from global layout:** `CanvasPlaceholder`, `ExperienceCanvas` as fixed backdrop.  
**Deprecate (delete if unused after migration):** `journey.ts`, `ExperienceCanvas.tsx`, `SystemCanvas.tsx`, `Core.tsx`, `DataField.tsx`, `CameraRig.tsx`, `StudioSection.tsx`.  
**Keep:** `TechStackPit.tsx` — lazy-loaded inside Stack section only.

---

## 3. New dependencies

Run in `frontend/`:

```bash
npm install @splinetool/react-spline lenis
```

| Package | Purpose |
|---------|---------|
| `@splinetool/react-spline` | Hero 3D scene from Spline editor |
| `lenis` | Smooth scroll; integrate with GSAP ScrollTrigger |

**Already installed (use, do not duplicate):** `gsap`, `@gsap/react`, `framer-motion`, `@react-three/fiber`, `@react-three/drei`, `three`.

### Environment variable

Add to `frontend/.env.example` and document in spec:

```
VITE_SPLINE_SCENE_URL=https://prod.spline.design/YOUR_SCENE/scene.splinecode
```

Ship with CSS fallback when URL is empty or tier is `static`.

---

## 4. Design tokens — Glass Systems

### 4.1 CSS (`frontend/src/index.css`)

Replace `.theme-brutal` with `.theme-glass` on `document.documentElement` (via `PublicLayout.tsx`).

**Palette:**

| Token | Value |
|-------|-------|
| Canvas | `#0A0E14` |
| Surface | `rgba(255,255,255,0.04)` + `backdrop-blur-xl` |
| Elevated | `rgba(255,255,255,0.07)` |
| Border | `rgba(255,255,255,0.08)` |
| Ink | `#F4F7EF` |
| Muted | `#8B949E` |
| Accent | `#087F8C` (CMS via `--glass-accent` RGB channels) |
| Accent 2 | `#E56B4B` |

**New utilities to add:**

```css
.glass-field {
  /* subtle dark mesh — static, no heavy animation */
  background:
    radial-gradient(ellipse 80% 50% at 70% 20%, rgba(8, 127, 140, 0.12), transparent),
    radial-gradient(ellipse 60% 40% at 20% 80%, rgba(229, 107, 75, 0.08), transparent),
    #0a0e14;
}

.glass-surface {
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
  box-shadow: 0 24px 80px rgba(0, 0, 0, 0.35);
  backdrop-filter: blur(20px);
}

.glass-badge {
  /* replaces .brutal-badge */
  @apply inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-3 py-1.5 font-mono text-[10px] uppercase tracking-[0.22em] text-glass-muted backdrop-blur-xl;
}
```

**Migration strategy:** Add `glass-*` Tailwind colors alongside `brutal-*` initially, then bulk-replace in public feature files. Admin panel can stay on existing shadcn theme (do not restyle admin unless classes break).

### 4.2 Tailwind (`frontend/tailwind.config.js`)

Add `glass` color scale mirroring current `brutal`:

```js
glass: {
  bg: '#0A0E14',
  surface: 'rgba(255,255,255,0.04)',
  elevated: 'rgba(255,255,255,0.07)',
  line: 'rgba(255,255,255,0.08)',
  ink: '#F4F7EF',
  muted: '#8B949E',
  accent: 'rgb(var(--glass-accent) / <alpha-value>)',
  accent2: 'rgb(var(--glass-accent2) / <alpha-value>)',
},
```

Rename CSS vars: `--brutal-accent` → `--glass-accent`, `--brutal-accent2` → `--glass-accent2` in `PublicLayout.tsx` `hexToRgbChannels` effect.

### 4.3 JS tokens (`frontend/src/features/public/design/tokens.ts`)

Rename export `STUDIO` → `GLASS`:

```ts
export const GLASS = {
  radius: 'rounded-2xl',
  radiusLg: 'rounded-3xl',
  eyebrow: 'font-mono text-[11px] uppercase tracking-[0.28em] text-glass-accent',
  title: 'font-display text-4xl font-bold leading-[0.95] text-glass-ink md:text-6xl',
  titleLg: 'font-display text-5xl font-bold leading-[0.95] text-glass-ink md:text-7xl',
  subtitle: 'text-base leading-relaxed text-glass-muted md:text-lg',
  card: 'glass-surface transition hover:-translate-y-1 hover:border-glass-accent/35',
  pill: 'inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-4 py-2 text-sm text-glass-muted backdrop-blur-xl hover:text-glass-accent',
} as const
```

Use `font-display` (Instrument Sans) for headlines instead of `font-brutal` (Bricolage) — cleaner Linear-like feel. Optional: keep Bricolage for hero name only.

---

## 5. Lenis + ScrollTrigger integration

### New file: `frontend/src/features/public/hooks/useLenisScroll.ts`

```ts
import Lenis from 'lenis'
import { ScrollTrigger } from '@/lib/gsap'
import { useEffect } from 'react'

export function useLenisScroll(enabled = true) {
  useEffect(() => {
    if (!enabled) return
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    if (reduced) return

    const lenis = new Lenis({ lerp: 0.08, smoothWheel: true })
    lenis.on('scroll', ScrollTrigger.update)

    ScrollTrigger.scrollerProxy(document.documentElement, {
      scrollTop(value) {
        if (arguments.length && value !== undefined) {
          lenis.scrollTo(value, { immediate: true })
        }
        return lenis.scroll
      },
      getBoundingClientRect() {
        return { top: 0, left: 0, width: window.innerWidth, height: window.innerHeight }
      },
    })

    const raf = (time: number) => {
      lenis.raf(time)
      requestAnimationFrame(raf)
    }
    requestAnimationFrame(raf)

    ScrollTrigger.addEventListener('refresh', () => lenis.resize())
    ScrollTrigger.refresh()

    return () => {
      lenis.destroy()
      ScrollTrigger.scrollerProxy(document.documentElement, {})
    }
  }, [enabled])
}
```

Call from `PublicLayoutInner` (public routes only).  
Update `HomePage.tsx` scroll progress tracker to use Lenis-compatible scroll or keep documentElement ScrollTrigger (should work via scrollerProxy).

---

## 6. Spline hero

### New files

**`frontend/src/features/public/components/SplineFallback.tsx`**
- CSS-only: `glass-field` + pulsing radial gradient orb
- Used when: `getRenderTier() === 'static'`, reduced motion, missing `VITE_SPLINE_SCENE_URL`, or Spline load error

**`frontend/src/features/public/components/SplineScene.tsx`**
```tsx
import { lazy, Suspense } from 'react'
import { SplineFallback } from './SplineFallback'
import { getRenderTier } from '@/lib/capability'

const Spline = lazy(() => import('@splinetool/react-spline'))

export function SplineScene({ className }: { className?: string }) {
  const url = import.meta.env.VITE_SPLINE_SCENE_URL
  const tier = getRenderTier()
  if (tier === 'static' || !url) return <SplineFallback className={className} />

  return (
    <Suspense fallback={<SplineFallback className={className} />}>
      <Spline scene={url} className={className} />
    </Suspense>
  )
}
```

### Spline scene brief (for designer / site owner)

Create in [Spline](https://spline.design):

- **Subject:** Glass transmission orb OR abstract service nodes (API → service → DB). **No text in 3D.**
- **Composition:** Object in **right 40%** of frame; left side empty/dark.
- **Colors:** Teal `#087F8C`, coral `#E56B4B`, dark bg `#0A0E14`.
- **Interaction:** Subtle mouse parallax.
- Export → Code → React → copy URL to `VITE_SPLINE_SCENE_URL`.

### Hero rewrite: `frontend/src/features/public/sections/HeroSection.tsx`

**Remove:**
- Scatter sticker pool (`SCATTER_POOL`, `randomScatter`, mouse/touch scatter)
- Hardcoded `PROOF_CARDS` with “Data pipelines”
- Dependency on global 3D canvas

**Layout:**
```
┌─────────────────────────────────────────────────┐
│  [availability pill]                    (top) │
│  ┌──────────────────┐  ┌─────────────────────┐  │
│  │ Badge (degree)   │  │                     │  │
│  │ MUFeez Hanif     │  │   SplineScene       │  │
│  │ (SplitText)      │  │   (right column)    │  │
│  │ Subheadline      │  │                     │  │
│  │ CTAs             │  │                     │  │
│  │ Glass stat chips │  └─────────────────────┘  │
│  └──────────────────┘                           │
│           Scroll hint                         │
└─────────────────────────────────────────────────┘
```

**GSAP:** SplitText on headline → stagger `yPercent` + opacity on load. Reuse pattern from existing `useGSAP` in hero.

**Framer:** CTA `whileHover={{ scale: 1.02 }}`, availability pill fade-in.

**Proof chips (replace PROOF_CARDS):**
1. Backend systems — APIs, auth, production services
2. Service architecture — scalable backends, clean contracts
3. Product delivery — end-to-end ownership

**Fallback copy (if CMS empty):**
- Role badge: `BS Computer Science · FAST NUCES`
- Subheadline: `Software engineer focused on backend — APIs, services, and systems that stay calm in production.`

**Left column wash:** Add `absolute inset-y-0 left-0 w-[55%] bg-gradient-to-r from-glass-bg via-glass-bg/95 to-transparent pointer-events-none -z-10` so text never competes with Spline.

---

## 7. Layout changes

### `frontend/src/layouts/PublicLayout.tsx`

```diff
- document.documentElement.classList.add('theme-brutal')
+ document.documentElement.classList.add('theme-glass')

- <CanvasPlaceholder tier={tier} />
- <div className="brutal-grid ..." />

+ useLenisScroll()
+ <div className="glass-field pointer-events-none fixed inset-0 z-0" aria-hidden />

- bg-brutal-bg
+ bg-glass-bg

Wrap Outlet:
+ <AnimatePresence mode="wait">
+   <motion.div key={pathname} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} transition={{ duration: 0.35 }}>
      <Outlet />
+   </motion.div>
+ </AnimatePresence>
```

Remove `CanvasPlaceholder` import. Keep `Cursor`, `FloatingMenu`, `ChatWidget`, `BootLoader`.

---

## 8. Section-by-section work

Homepage order (unchanged):

```
Hero → About → Work → Services → Process → Career → Stack → Telemetry → Blog → Writing* → FAQ → Contact → Footer
```

Nav config: `frontend/src/features/public/config/siteNav.ts` — keep indices 01–10.

| File | Work required |
|------|---------------|
| `SectionChrome.tsx` | Tones: `void` (default), `glass` (muted band), `elevated` (dark panel). Dark text colors. Keep GSAP `SectionIntro` reveals. |
| `SectionBackdrop.tsx` | `bg-glass-bg/80 backdrop-blur-sm` for readability over glass-field |
| `AboutSection.tsx` | Glass bento grid; GSAP stagger on paragraphs |
| `WorkSection.tsx` | Keep ScrollTrigger pin+scrub; restyle to `glass-surface` + dark detail panel; remove `studio-dark` cream pairing |
| `ServicesSection.tsx` | Glass cards; Framer layout + GSAP stagger |
| `ProcessSection.tsx` | **Upgrade:** horizontal scroll-scrub timeline (GSAP ScrollTrigger pin horizontal track) — replace static 4-card grid |
| `CareerSection.tsx` | Glass timeline; ScrollTrigger batch reveal |
| `TechStackSection.tsx` | Wrap R3F pit in glass frame; intersection fade-in |
| `TelemetrySection.tsx` | Slim glass marquee; labels: Projects live, Conversations, etc. |
| `BlogSection.tsx` | GLASS tokens; dark cards |
| `WritingSection.tsx` | Same |
| `FaqSection.tsx` | Glass accordion styling |
| `ContactSection.tsx` | Dark glass form; Framer focus ring animation |
| `SiteFooter.tsx` | Dark elevated band; keep KineticText |
| `FloatingMenu.tsx` | Glass pill nav; Framer `layoutId="nav-active"` on active link |
| `BootLoader.tsx` | Dark terminal; copy: `Initializing portfolio…` / `Loading sections…` — not “PortfolioOS Studio” |
| `BlogIndexPage.tsx` | Full dark glass restyle |
| `BlogPostPage.tsx` | Dark prose theme; highlight.js theme swap to a dark theme (e.g. `github-dark`) |
| `ProjectPage.tsx` | Dark glass case study layout |

### Motion hook consolidation

Extend `frontend/src/features/public/hooks/useScrollReveal.ts` OR add `useSectionReveal.ts`:

- Default: `y: 48, autoAlpha: 0` → in, `duration: 0.85`, `stagger: 0.1`
- `gsap.matchMedia()`: skip on `(prefers-reduced-motion: reduce)`
- Trigger: `start: 'top 88%'`, `once: true`

Apply `[data-reveal]` attribute pattern across sections for consistency.

---

## 9. Identity & copy sweep

**Rule:** Owner is a **backend-focused software engineer**. Never primary-label as “data engineer.”

### Files to update

| File | Action |
|------|--------|
| `backend/app/content/portfolio_data.py` | Hero, about, services, FAQ, experience role titles |
| `frontend/src/features/public/demo/fallbackSite.ts` | Mirror all public copy |
| `frontend/src/features/public/sections/HeroSection.tsx` | Fallback strings + proof chips |
| `frontend/src/features/public/sections/BlogSection.tsx` | Subtitle |
| `frontend/src/features/public/BlogIndexPage.tsx` | Meta + PageIntro subtitle |

### Copy examples

**Hero subheadline:**
> Software engineer focused on backend — building reliable APIs, services, and distributed systems that stay calm in production.

**About heading:**
> Building the infrastructure behind modern applications

**About body (lead):**
> I specialize in backend systems — REST and real-time APIs, service design, and the kind of infrastructure that keeps products stable under load.

**Blog subtitle:**
> Deep dives on backend systems, API design, and lessons from building in production.

**Services lead:**
> Backend engineering, API design, system architecture, and full-stack product builds.

**FAQ availability:**
> Yes — open to backend and full-stack opportunities, on-site in Karachi or remote.

**Do NOT remove** Kafka/streaming projects from portfolio — describe them as backend/streaming systems, not “data engineering” identity.

### Sync CMS after backend edits

```bash
cd backend && uv run python -m app.sync_content
```

---

## 10. Files to delete (after migration verified)

| File | Reason |
|------|--------|
| `frontend/src/features/public/sections/StudioSection.tsx` | Unused on homepage |
| `frontend/src/features/public/three/ExperienceCanvas.tsx` | Replaced by Spline hero |
| `frontend/src/features/public/components/CanvasPlaceholder.tsx` | No global canvas |
| `frontend/src/features/public/three/journey.ts` | Scroll camera for removed canvas |
| `frontend/src/features/public/three/SystemCanvas.tsx` | Unused if only ExperienceCanvas was wired |
| `frontend/src/features/public/three/Core.tsx` | Same |
| `frontend/src/features/public/three/DataField.tsx` | Same |
| `frontend/src/features/public/three/CameraRig.tsx` | Same |

Clean up `scrollState.journeyActive` in `HomePage.tsx` and `scrollState.ts` if nothing reads it after removal.

**Keep:** `frontend/src/features/public/three/TechStackPit.tsx`

---

## 11. Performance & accessibility checklist

- [ ] `getRenderTier()` from `frontend/src/lib/capability.ts`: mobile `<768px` → `static` (no Spline, no Lenis)
- [ ] `prefers-reduced-motion: reduce` → no Lenis, no ScrollTrigger pin/scrub, no SplitText animation
- [ ] Spline lazy-loaded only on homepage (`HeroSection`), not on `/blog` or `/projects/:slug`
- [ ] Spline and TechStackPit never mount simultaneously (Stack is far below fold — OK)
- [ ] Call `ScrollTrigger.refresh()` after: CMS data load, Spline `onLoad`, route change, WorkSection pin mount
- [ ] `npm run type-check` passes
- [ ] `npm run lint` passes on changed files

---

## 12. Implementation order (strict)

Execute in this sequence to avoid broken intermediate states:

1. **Install deps** + add `VITE_SPLINE_SCENE_URL` to `.env.example`
2. **Theme foundation** — `theme-glass`, tailwind colors, `GLASS` tokens, `glass-field` utility
3. **PublicLayout** — remove global canvas/grid; apply dark bg; wire Lenis
4. **Hero** — SplineScene + HeroSection rewrite (biggest visual win)
5. **SectionChrome + SectionBackdrop** — dark shell tones
6. **Sections batch 1** — About, Work, Services, Process
7. **Sections batch 2** — Career, Stack, Telemetry, Blog, Writing, FAQ, Contact, Footer
8. **Framer polish** — nav layoutId, route transitions, BootLoader
9. **Subpages** — BlogIndex, BlogPost, ProjectPage
10. **Copy sweep** — portfolio_data.py, fallbackSite.ts, sync_content
11. **Delete deprecated 3D files** + clean scrollState
12. **QA** — desktop, mobile, reduced motion, empty Spline URL fallback

---

## 13. Acceptance criteria (definition of done)

1. Homepage is **dark-first** with glass surfaces — no cream `#F4F7EF` on public pages.
2. Hero name sits on a **clean dark field** — no 3D object behind the headline text.
3. Scroll feels **smooth** on desktop (Lenis) with GSAP reveals and Work section pin intact.
4. Spline loads in hero right column OR CSS fallback shows without layout shift.
5. All public copy positions owner as **backend software engineer** — zero “data engineer” as primary identity.
6. Global `ExperienceCanvas` is **removed** from layout.
7. Type-check and lint pass.
8. Admin panel still functional (no required admin restyle).

---

## 14. Key file reference map

```
frontend/src/
├── layouts/PublicLayout.tsx          # theme class, Lenis, remove canvas, route motion
├── index.css                         # theme-glass, glass utilities
├── tailwind.config.js                # glass colors
├── lib/gsap.ts                       # already has SplitText — use it
├── lib/capability.ts                 # render tier gating
├── features/public/
│   ├── HomePage.tsx                  # scroll progress, section order
│   ├── design/tokens.ts              # GLASS tokens
│   ├── config/siteNav.ts             # nav items
│   ├── demo/fallbackSite.ts          # offline copy
│   ├── hooks/useLenisScroll.ts       # NEW
│   ├── hooks/useScrollReveal.ts      # extend
│   ├── components/
│   │   ├── SplineScene.tsx           # NEW
│   │   ├── SplineFallback.tsx        # NEW
│   │   ├── FloatingMenu.tsx
│   │   ├── SectionChrome.tsx
│   │   ├── BootLoader.tsx
│   │   └── SiteFooter.tsx
│   ├── sections/                     # all *Section.tsx files
│   ├── BlogIndexPage.tsx
│   ├── BlogPostPage.tsx
│   └── ProjectPage.tsx
│   └── three/
│       └── TechStackPit.tsx          # KEEP

backend/app/content/portfolio_data.py   # CMS seed copy
portfolio.config.yaml                   # accent_color #087F8C
```

---

## 15. Commands reference

```bash
# Frontend dev
cd frontend && npm install && npm run dev

# After backend copy changes
cd backend && uv run python -m app.sync_content

# Verify
cd frontend && npm run type-check && npm run lint
```

---

## 16. Notes for Claude Sonnet

- **Minimize scope creep:** Do not refactor admin UI or backend API shapes.
- **Match existing patterns:** Use `useGSAP` from `@/lib/gsap`, React Query for data, existing section props/types.
- **Do not commit** unless the user asks.
- **Do not edit** this spec file during implementation.
- If Spline URL is unavailable, ship CSS `SplineFallback` — do not block the rest of the redesign.
- Prefer bulk class migration `brutal-*` → `glass-*` in `features/public/` only.
- GSAP SplitText may require Club GreenSock license — it is already imported in the project; use it.

---

*Generated for PortfolioOS Glass Systems redesign. Theme: dark-first Glass Systems. Identity: backend-focused software engineer.*
