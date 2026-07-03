# Prompt 08 — Design System Foundation

> Attach `prompts/plan.md` as context. Prompts 01–03 complete (backend + public site data layer exist).

## Context

Site is not just a dev portfolio — it doubles as personal brand site, blog, and client-acquisition tool. Visual bar must read as a paid agency built it, not a template. Creative direction: **"Cinematic Technical Craftsmanship"** — dark-mode-first, single accent color, generous whitespace, one premium 3D moment (hero), restrained motion everywhere else. This prompt lays the foundation every later prompt (09–11) builds on. Do this before any 3D/motion work.

## Mandatory tooling
- Consult the `ui-ux-pro-max` skill (`.claude/skills/ui-ux-pro-max/SKILL.md`) before making any style/typography/color/spacing decision — pull from its style/palette/font-pairing database, don't freehand it.
- Required libraries across prompts 08–11: **framer-motion** (already installed), **gsap** + `ScrollTrigger` (scroll-driven sequences), **three.js** + **@react-three/fiber** + **@react-three/drei** (3D), **shadcn/ui** components sourced from **21st.dev** registry URLs wherever an equivalent exists — don't hand-roll a component 21st.dev already has vetted.

### 1. Tailwind + shadcn/ui
- Install Tailwind CSS in `/frontend` (Vite plugin, not PostCSS config drift). Configure `tailwind.config.js` content globs for `src/**/*.{jsx,tsx}`.
- Init shadcn/ui (`npx shadcn@latest init`), pick neutral base color, CSS variables mode (needed so dark/light tokens stay swappable).
- Remove now-redundant plain CSS in `src/index.css` — keep only Tailwind directives + global resets.

### 1b. Install required libraries
- `npm install gsap three @react-three/fiber @react-three/drei` in `/frontend` (framer-motion already present). These are foundational for prompts 09–10, install now so later prompts don't redo setup.

### 2. Design tokens
- Single accent color (pick one HSL, expose as `--accent` CSS var + Tailwind `accent` color extension). No second "secondary" accent — restraint is the brand.
- Type scale: one display font for headings (variable font, self-hosted via `@fontsource` — no Google Fonts CDN call, avoid layout shift / privacy ping), one system-stack body font.
- Spacing scale: stick to Tailwind defaults, no custom spacing scale (avoid bespoke-token sprawl).
- Motion tokens: durations (150ms micro, 300ms standard, 600ms hero-scale) and one easing curve (`cubic-bezier` exported as JS const for framer-motion + CSS var for pure-CSS transitions). Respect `prefers-reduced-motion` globally — wrap in a `useReducedMotion` gate, no animation should be unskippable.

### 3. Layout primitives
- `Container` component (max-width, responsive padding) — every section uses it, no ad-hoc width math per section.
- `Section` component (consistent vertical rhythm between homepage sections).
- Dark/light toggle wired to `prefers-color-scheme` by default, manual override persisted in `localStorage`.

### 4. shadcn component registry readiness
- Confirm `npx shadcn add <21st.dev component url>` works end-to-end with one trivial test component (e.g. a Button variant) before prompt 09 lands the 3D hero registry components.

## Acceptance criteria
- [ ] `npm run build` succeeds with Tailwind + shadcn wired, zero unused-CSS bloat (check generated bundle size sane, no Bootstrap-scale CSS).
- [ ] Toggling OS dark/light mode flips site theme with no flash-of-wrong-theme on load.
- [ ] One test shadcn component installed via 21st.dev registry URL renders correctly.
- [ ] `prefers-reduced-motion: reduce` disables all non-essential motion site-wide (verify via DevTools emulation).
- [ ] No hardcoded hex colors outside the token file — grep confirms.
