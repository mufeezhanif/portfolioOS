# Prompt 05 — Agents: Interview, Blog Pipeline, Resume, GitHub Sync

> Attach `prompts/plan.md` as context. Prompts 01–04 complete.

## Context

The content factory. Admin-side agents that turn a GitHub repo + a conversation with Mufeez into case studies, blogs, LinkedIn posts, tags, and tailored resumes. All agent prompts live in the `prompts` registry (seed them with versioned defaults); all calls go through the LLMRouter with `feature` tags.

## Tasks

### 1. GitHub sync (`app/services/github/`)
- GitHub REST API client (PAT from env). Nightly APScheduler job + manual admin "Sync now" button: for each project with `github_url` → stars, forks, last_commit_at, recent commits, languages, README.
- Stale detection: no commit in 90 days → flagged in admin dashboard.
- Repo reader for the interview agent: file tree, README, key files (entrypoints, configs, largest source files), recent commit messages — assembled into a capped context bundle (~15k tokens max, prioritize README > tree > entrypoints).

### 2. AI Project Interview Agent
- Admin flow: pick project → agent reads repo bundle → opens chat session. Agent asks targeted questions one at a time: the problem, architecture choices, hardest bug, trade-offs, metrics, lessons. It references actual code/commits it saw ("I see a Kafka consumer in `pipeline/consumer.py` — why consumer groups here?").
- Mufeez answers in **text or voice** (browser MediaRecorder → `POST /api/admin/interviews/{id}/audio` → Groq Whisper → transcript inserted as his answer).
- 6–10 questions, then agent produces `structured_json` (problem, approach, architecture, hardest_bug, lessons, metrics) + a full case study markdown draft → saved to `case_studies` as draft. Session resumable; transcript stored in `interview_sessions`.
- Admin UI: chat interface with voice record button, "wrap up early" action, side panel showing facts extracted so far.

### 3. Blog pipeline
- "Generate blog post" on a case study → long-form post (hook intro, narrative structure, code blocks preserved, honest tone — registry prompt `blog.generate`).
- Review screen: markdown editor with preview, inline regenerate-selection action ("rewrite this section: <instruction>").
- One-click publish → `blog_posts` published → auto re-ingested into RAG → appears on public `/blog`.

### 4. LinkedIn multiplier
- After blog generation: 3 variants — hook-style, technical deep-dive, story format (registry prompts `linkedin.hook|deep|story`). Shown side by side; editable; copy-to-clipboard. Stored on the blog post record.

### 5. Auto-tagging & skill extraction
- On case study finalize: agent extracts skills/technologies with evidence pointers (which section/file proves it) → **diff view** in admin: new skills, new evidence on existing skills, suggested removals. Approve/reject per item; approved items update `skills` + `skill_evidence` (public chips update automatically).

### 6. Resume generator
- Structured resume data in `site_settings` (or dedicated table): education, experience refs, project refs.
- **Dynamic resume by role (public):** visitor picks Backend / Data / ML → reorders + re-emphasizes sections (deterministic rules + cached AI summaries — must not cost tokens per visitor; cache per role, invalidate on content change) → PDF download. PDF via **WeasyPrint** (HTML/CSS template → clean single-page PDF).
- **JD-tailored resume (admin):** paste JD → agent (smart tier) selects most relevant projects/skills, rewrites bullets toward JD language **without fabricating anything** (hard instruction in registry prompt), outputs JSON → rendered to PDF. Saved to `resume_versions` with the JD.

### 7. Live Build Ticker (public)
- Weekly job: last 7 days of commits across synced repos → agent filters noise (lockfiles, typos, merges) → ≤3 human-readable one-liners ("Fixed a consumer-group rebalance bug in sensor-pipeline"). Stored; rendered as subtle strip under the Live Status banner, each linking to its commit. Quiet week → falls back to site_settings status text.

### 8. Prompt registry UI
- Admin Prompts section upgrade: edit creates a new version (old kept); activate/rollback per key; "test run" button executes the prompt against a stored fixture input and shows output before activating.

## Acceptance criteria
- [ ] Full loop works: pick repo → interview (incl. one voice answer) → case study draft → blog generated → edited → published → project chatbot answers a question using the new content.
- [ ] LinkedIn variants generate and are editable/copyable.
- [ ] Tag diff approval updates public skill chips with evidence links.
- [ ] JD paste → tailored PDF downloads; nothing in it is fabricated (spot-check vs source data).
- [ ] Role-switch resume on public site serves cached output (no LLM call per visitor — verify via `llm_calls`).
- [ ] GitHub sync updates stars/commits; stale project flagged; ticker shows filtered commit lines.
- [ ] Every agent prompt is in the registry — grep confirms no hardcoded agent prompts in code.
