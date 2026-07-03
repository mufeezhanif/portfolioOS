# Prompt 06 — Intelligence & Ops: CRM, Discord, Observability, Self-Improvement

> Attach `prompts/plan.md` as context. Prompts 01–05 complete.

## Context

Make the system feel alive: leads become a pipeline, the bot reports to Discord, every token is accounted for, and the chatbot learns from its own failures. Add the worker container (APScheduler + discord.py) to docker-compose now.

## Tasks

### 1. Analytics dashboard (admin)
- Wire the placeholder dashboard: visitors/day chart, top pages, time-on-page per project, section drop-off funnel (section_view order), persona breakdown, resume/Calendly/demo click counts. Recharts; date range picker; queries aggregated server-side.
- **Hot lead detection:** session with resume click + Calendly click (or 3+ min on a case study + contact view) → flagged event → Discord alert.

### 2. Lead CRM
- Kanban board (`/admin/leads`): New / Replied / Call Booked / Proposal Sent / Won / Lost. Drag between stages; detail drawer: message, enrichment, linked chat conversation, event timeline, notes.
- Enrichment on arrival: email domain → company name/site/description via free lookup (favicon + homepage title scrape + agent summary; no paid API).
- AI-drafted next action per stage (registry prompt `crm.followup`): contextual reply/follow-up referencing what they viewed ("they spent 4 min on the IoT case study — lead with that"). Copy-to-clipboard.
- Stale lead nudge: >4 days in New/Replied without activity → flagged in daily digest.

### 3. Chat-to-email handoff (public)
- Trigger: conversation hits 3+ visitor messages OR mentions availability/pricing/hiring (keyword + classifier check) → bot offers: "Want me to send this thread plus relevant case studies to your inbox?" → inline email capture → summary email sent (SMTP via free tier — Brevo or Resend free plan; provider behind a small interface) → lead created with stage New, persona, conversation linked, flagged warm.

### 4. Discord bot (worker container, discord.py)
- **Lead alert:** new lead/hot-lead → embed with name, persona, score, message excerpt, top viewed pages + AI-drafted reply suggestion.
- **Daily digest (configurable hour):** visitors, top project, chatbot conversations + low-confidence count, leads by stage, stale-lead nudges, LLM spend today.
- **Slash command `/publish project <name>`:** triggers blog generation for that project's latest case study; replies with admin review link.
- Bot token/channel IDs from env; graceful no-op if unset (OSS users may skip Discord).

### 5. Token & latency observability panel (admin)
- From `llm_calls`: cost per feature (stacked bar), tokens/day, p50/p95 latency per feature, fallback events count, provider mix, error rate.
- **Monthly budget cap** (`AI_MONTHLY_BUDGET_USD`): at 80% → Discord warning; at 100% → graceful degradation — public chat answers only from cached identical-question answers or returns "monthly AI budget reached" message; admin agents require explicit override flag. Status banner in admin when degraded.

### 6. Chatbot Gap Miner (weekly job)
- Cluster last 30 days of low-confidence/no-answer chat questions (embed → cosine similarity grouping; no heavy ML deps — simple greedy clustering fine).
- Admin "Content Gaps" view: clusters ranked by frequency ("12 visitors asked about Kafka rebalancing in Project X"). Actions per cluster: **Draft FAQ answer** (agent drafts → approve → saved to faqs → auto-ingested into RAG) or **Send to blog pipeline**. Resolved clusters tracked — the self-improving loop closes.

### 7. Health monitors (nightly jobs)
- **Demo health:** HTTP check every project `demo_url` (status + response time; Playwright screenshot optional behind a flag). Failure → `demo_healthy=false` (public button auto-hides) + Discord alert. Recovery → restore + notify.
- **Site health:** crawl public pages — broken internal links, missing OG tags, API/DB health probes. Failures in daily digest.

### 8. Public `/system` + `/stats` pages
- **`/system` (meta status page):** "This site is a system." Mini architecture diagram (static SVG fine), live numbers from API: chunk count, conversations served, tokens this month, p95 chat latency, uptime, last deploy SHA (env var set at deploy) linking to the commit.
- **`/stats`:** public transparency dashboard — visitors this month, top projects, chatbot questions answered, monthly infra cost (manual config value + computed LLM spend). Cached 5 min server-side; no PII ever exposed.

## Acceptance criteria
- [ ] Contact form submission → enriched lead on kanban + Discord embed with AI reply draft, within seconds.
- [ ] Daily digest posts at configured hour with real numbers.
- [ ] `/publish project <name>` from Discord kicks off blog generation.
- [ ] Budget set to $0.01 → public chat degrades gracefully; admin shows degraded banner; Discord warned.
- [ ] Seeded low-confidence questions → Gap Miner clusters them → approving a drafted FAQ makes the chatbot answer that question correctly.
- [ ] Killing a demo URL → public demo button hidden after nightly job + alert sent.
- [ ] `/system` and `/stats` show live, non-PII numbers. Worker container runs all jobs on schedule in docker compose.
