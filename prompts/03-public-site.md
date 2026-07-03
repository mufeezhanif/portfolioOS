# Prompt 03 — Public Portfolio Site

> Attach `prompts/plan.md` as context. Prompts 01–02 complete.

## Context

The public face: all 11 sections, case study pages, persona detection, analytics capture. Design goal: distinctive, fast, technical-but-warm — NOT a generic AI-generated template. Dark-mode-first, single accent color, generous whitespace, subtle motion (framer-motion, respect `prefers-reduced-motion`). All content comes from `/api/public/*` — zero hardcoded copy.

## Tasks

### 1. Homepage sections (in order, all data-driven)
1. **Hero** — name, role line, value-prop sentence, primary CTA (adapts to persona, see task 4), GitHub/LinkedIn links.
2. **Live Status banner** — current focus text from site_settings + availability chip.
3. **Services & Expertise** — service cards.
4. **FAQ / How I Work** — accordion.
5. **Featured Projects** — cards: name, one-liner, stack chips, stars, links to case study page. Hide "Live Demo" button when `demo_healthy = false`.
6. **Categorized Skills** — grouped chips. Each chip clickable → popover listing evidence (skill_evidence): projects, commits, posts. Skills without evidence don't render (evidence-linked skill chips).
7. **Experience** — professional + leadership timeline.
8. **Hackathons & Achievements** — spotlight grid.
9. **Social Proof & Technical Anchors** — testimonials/quotes + GitHub stats from site data.
10. **Writing** — Medium feed cards (title, excerpt, "Read on Medium →"). Backend job fetches RSS (`feedparser`) hourly, caches in DB; endpoint `GET /api/public/writing`.
11. **Contact / Inbound Engine** — form (name, email, message, optional budget/type select) → `POST /api/public/leads` (rate-limited, honeypot field for spam). Calendly link beside it.

### 2. Case study + blog pages
- `/projects/:slug` — long-form case study rendered from markdown (`react-markdown` + `rehype-highlight` for code blocks), sticky table of contents from headings, project meta header (stack, repo link, stars), reading progress bar. Placeholder slot for chat widget (prompt 04).
- `/blog` index + `/blog/:slug` for standalone posts.
- SEO without Next.js: `react-helmet-async` per-route title/description/OG tags; backend serves `/sitemap.xml` and `/robots.txt`; prerender-friendly markup. Add OG image per project (static template for now).

### 3. Analytics capture (self-built, cookieless)
- Tiny frontend tracker (`src/lib/analytics.ts`): session id = random uuid in `sessionStorage` (no cookies). Sends batched events via `navigator.sendBeacon` to `POST /api/public/events`: pageview, section_view (IntersectionObserver), time_on_page (visibilitychange), clicks on resume/Calendly/GitHub/demo links, scroll depth.
- Backend hashes session id with a server salt before storage. Rate-limited, payload schema validated.

### 4. Visitor persona detection
- Client-side heuristic (`src/lib/persona.ts`): referrer (linkedin.com → recruiter; news.ycombinator/github → developer; google + services landing → client), UTM params, click pattern (resume click → recruiter; services dwell → client). Persisted in sessionStorage; sent with events.
- Hero CTA adapts: recruiter → "Download Resume + Book a Call"; client → "Discuss Your Project"; developer → "Read the Engineering Deep-Dives"; unknown → default. Subtle — only CTA text/order changes, no layout jumps.

### 5. Polish
- Lighthouse ≥ 90 performance/SEO/accessibility: code-split routes, lazy-load below-fold sections, font subsetting, image lazy-loading.
- Mobile responsive throughout. 404 page. Footer with "Powered by PortfolioOS" link (removable via config later).

## Acceptance criteria
- [ ] All 11 sections render from API data; editing in admin reflects on the site after refresh.
- [ ] Case study page renders markdown with highlighted code + working TOC.
- [ ] Contact form creates a `leads` row; honeypot submissions silently dropped.
- [ ] Events appear in `analytics_events` with hashed sessions; no cookies set.
- [ ] Visiting with `?utm_source=linkedin` or a LinkedIn referrer switches the hero CTA to recruiter mode.
- [ ] Lighthouse: performance/SEO/a11y ≥ 90 on the production build. No Next.js.
