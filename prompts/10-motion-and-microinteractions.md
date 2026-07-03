# Prompt 10 — Motion & Microinteractions

> Attach `prompts/plan.md`, `prompts/08-design-system-foundation.md`, `prompts/09-3d-hero-experience.md` as context. Prompts 08–09 complete.

## Mandatory tooling
- Consult `ui-ux-pro-max` skill for animation timing/hierarchy guidance (Priority 7 "Animation" rules: 150–300ms, motion conveys meaning, respect reduced-motion) before adding any new interaction.
- **framer-motion** for all React-driven interactions in this prompt (scroll reveals, card tilt, magnetic CTAs, route transitions). **GSAP + ScrollTrigger** for the reading-progress bar and any scroll-pinned sequence that needs timeline scrubbing framer-motion doesn't handle cleanly. Don't mix both libraries for the same single interaction — pick one per effect.
- Where a 21st.dev component already implements an effect (e.g. magnetic button, animated progress bar), install via `npx shadcn add <url>` and re-theme rather than hand-rolling.

## Context

Everything below the hero stays light — no more WebGL. Premium feel here comes from disciplined framer-motion use: restrained, purposeful, fast. This is where "client-sharing" polish lives — the difference between a portfolio and a brand site is in these details.

## Tasks

### 1. Scroll reveals
- Each homepage section (Services, FAQ, Featured Projects, Skills, Experience, Achievements, Social Proof, Writing, Contact) fades/slides into view on `whileInView`, staggered children where it's a grid (project cards, skill chips). Use motion tokens from prompt 08 (no new ad-hoc durations).
- Trigger once per section (`viewport={{ once: true }}`) — no re-animating on scroll-back, that reads as gimmicky.

### 2. Card interactions
- Project cards: subtle tilt-on-hover (mouse-position-driven, framer-motion `useMotionValue` + `useTransform`, max ~6deg) + shadow lift. Disable on touch devices (no hover state to fake).
- Skill chips: scale+glow on hover, popover (evidence list) animates in with a quick scale-from-origin, not a generic fade.

### 3. CTA & button microinteractions
- Magnetic effect on primary CTAs (button shifts slightly toward cursor within a small radius) — hero CTA and Contact submit button only. Not every button — overuse kills the effect.
- Loading/success states on the Contact form submit button (spinner → checkmark morph), not a static "Sending...".

### 4. Page/section transitions
- Route transitions (`AnimatePresence` in the router root) between homepage, `/blog`, `/blog/:slug`, `/projects/:slug` — a quick cross-fade + slight vertical slide, ≤300ms, matches motion tokens.
- Reading progress bar on case study/blog post pages (`useScroll` + fixed top bar), per `03-public-site.md` task 2.

### 5. Text reveal
- Hero headline and section headings: staggered word/line reveal on first paint/scroll-into-view (split text via a small utility, not a heavy library) — used sparingly, headings only, never body copy.

## Acceptance criteria
- [ ] All listed animations respect `prefers-reduced-motion` (verify via DevTools emulation — falls back to instant state changes).
- [ ] Card tilt disabled on touch — verify via mobile emulation, no stuck hover states.
- [ ] Route transitions don't cause layout shift or flash-of-unstyled-content between pages.
- [ ] No animation duration exceeds 600ms anywhere (grep framer-motion `duration` props to confirm).
- [ ] Lighthouse performance score unaffected (≥90) — motion is CSS-transform-based, not triggering layout/paint thrash.
