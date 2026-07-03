# Prompt 09 — 3D Hero Experience

> Attach `prompts/plan.md` and `prompts/08-design-system-foundation.md` as context. Prompt 08 complete (Tailwind/shadcn/tokens live).

## Mandatory tooling
- Consult `ui-ux-pro-max` skill (`.claude/skills/ui-ux-pro-max/SKILL.md`) for hero layout/hierarchy/style decisions before writing markup.
- Use **GSAP + ScrollTrigger** for any camera/scroll-driven 3D sequence (e.g. parallax depth on scroll past hero). Use **three.js / @react-three/fiber / @react-three/drei** if a custom scene is needed beyond the 21st.dev shader component. Use **framer-motion** for non-3D entrance/exit transitions on hero copy/CTAs. All four (gsap, three, @react-three/fiber, @react-three/drei) already installed per prompt 08.
- Source the hero itself from **21st.dev** (URL below) rather than hand-building from scratch.

## Context

One premium 3D moment for the whole site: the hero. Goal is "wow" on first 3 seconds without tanking mobile performance or burying the CTA. This is the single most important above-the-fold element for client conversion — must say "I build serious systems" within one glance, not "I found a cool npm package."

## Tasks

### 1. Install base component
- `npx shadcn add https://21st.dev/r/ravikatiyar162/animated-shader-hero` (WebGL shader bg, trust badge, headline, dual CTA — matches conversion goal out of the box).
- Re-theme it to design tokens from prompt 08 (accent color, font, spacing) — do not ship its default purple/SaaS palette.
- Wire `headline`, `subtitle`, `buttons` props to data from `/api/public/site` (`settings`) — zero hardcoded copy, per the project's data-driven rule (see `03-public-site.md`).

### 2. Persona-adaptive CTA (depends on 03-public-site.md persona detection)
- Primary CTA text swaps per detected persona: recruiter → "Download Resume", client → "Discuss Your Project", developer → "Read the Engineering Deep-Dives". Reuse the existing `src/lib/persona.ts` heuristic — do not re-implement.

### 3. Mobile + performance fallback
- Detect low-end device / mobile (`navigator.hardwareConcurrency`, viewport width, or `prefers-reduced-motion`) → swap WebGL shader for a static gradient/poster image. No 3D library should load its JS bundle on that path (code-split, dynamic `import()`).
- Loading state: skeleton/placeholder shown until shader canvas first paints — never show a blank hero.
- Hard budget: hero JS chunk (shader lib + component) ≤ 150KB gzip. Measure with build output, not guesswork.

### 4. Secondary ambient 3D (optional, only if budget allows)
- Behind the About/testimonials section only: `npx shadcn add https://21st.dev/r/designali-in/shader-animation` (Three.js ripple, self-contained, no props) as a subtle background — low opacity, doesn't compete with hero. Skip entirely if it risks the Lighthouse ≥90 target from `03-public-site.md`.

## Acceptance criteria
- [ ] Hero shader renders on desktop Chrome/Firefox/Safari at 60fps (verify via DevTools performance tab, no dropped frames).
- [ ] On a throttled mobile emulation (4x CPU slowdown), shader is replaced by static fallback — no jank, no 3D bundle loaded (check Network tab).
- [ ] Hero CTA text changes correctly under `?utm_source=linkedin` (recruiter) vs default (client-mode copy).
- [ ] Lighthouse performance score on the homepage stays ≥ 90 with the hero in place.
- [ ] `prefers-reduced-motion` disables shader animation entirely (static frame only).
