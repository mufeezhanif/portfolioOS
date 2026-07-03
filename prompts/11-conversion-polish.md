# Prompt 11 — Conversion & Client-Trust Polish

> Attach `prompts/plan.md` and prompts 08–10 as context. Prompts 08–10 complete.

## Mandatory tooling
- Consult `ui-ux-pro-max` skill for testimonial/social-proof layout patterns and trust-signal placement before building this section.
- Source testimonial carousel/grid, stats strip, and chat widget entry point from **21st.dev** registry components where available (search `testimonials`, `stats`, `chat` categories) — re-theme to design tokens, don't restyle from a generic template look. Use **framer-motion** for all entrance/success-state animation in this prompt; reserve **GSAP** only if a component requires timeline-based sequencing.

## Context

Site's actual job: turn strangers into clients, and make the blog/brand side feel credible to people who'll never read a line of code. This prompt is the conversion layer — trust signals, social proof, and the moments that decide whether a visiting client books a call or bounces.

## Tasks

### 1. Social proof section
- Testimonials/quotes component (carousel or grid — pick grid if count is small, carousel only if 5+, per `03-public-site.md` task 1.9). Each testimonial: name, role/company, quote, optional avatar. Pull from backend (`services.py` / site payload) — no hardcoded names.
- GitHub stats strip (stars, contributions) styled as a credibility badge row, not a raw widget embed.

### 2. Case study credibility
- Case study page header: client/project context line ("Built for X, Y outcome") above the fold, stack chips, repo + live demo links. This is the page a referred client actually reads — must read as a mini case study, not a changelog.
- Pull quote callouts within long-form markdown content (visually distinct blockquote style) for client testimonials embedded mid-article.

### 3. Contact flow trust
- Contact form: clear response-time expectation copy ("I reply within 24h") next to submit — reduces bounce from uncertainty. Calendly embed beside form per `03-public-site.md` task 1.11 — make it equally prominent, not a tiny afterthought link.
- Success state after submit: confirmation message + what happens next, not just a redirect.

### 4. Chat widget tie-in (if prompt 04-ai-core's chat is live)
- Floating chat entry point styled consistent with design tokens (accent color, motion duration from prompt 08/10) — persona-aware greeting ("Looking to hire? Ask me about availability.").

### 5. Final pass
- Run full Lighthouse + manual mobile pass across homepage, one case study, one blog post, contact flow.
- Confirm zero default/placeholder copy ("Lorem ipsum", "Your Company Here") anywhere — full content audit against backend seed data.

## Acceptance criteria
- [ ] Testimonials render from backend data, empty-state handled gracefully if none exist yet.
- [ ] Case study page reads as client-facing case study (outcome-first), verified against at least one real project.
- [ ] Contact form shows response-time copy + Calendly link with equal visual weight.
- [ ] Chat widget entry point matches design system (accent, motion), no default library styling leaking through.
- [ ] Final Lighthouse pass: performance/SEO/accessibility ≥ 90 on all four tested routes.
- [ ] No placeholder/lorem-ipsum content anywhere on the live build.
