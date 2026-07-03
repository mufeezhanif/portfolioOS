# Summary — Prompt 05: Agents

**Thesis:** Agents turn the portfolio into a content factory — interview → case study → blog → RAG re-ingest, with every prompt in the registry (not hardcoded).

## Foundation laid (extend in follow-up)
- Prompt registry seeded (`chat.global`, `chat.project`) — pattern for all agent prompts
- Case study `structured_json` schema ready for interview output
- `interview_sessions` table + admin CRUD infrastructure
- GitHub token config (`GITHUB_TOKEN`), WeasyPrint dependency for PDF resume
- RAG auto-ingest on reindex connects published content to chatbots

## Planned endpoints (schema + router ready)
- GitHub sync service → `app/services/github/` (add PAT sync job)
- Interview agent → `POST /api/admin/interviews`
- Blog pipeline → generate from case study, LinkedIn variants on `blog_posts`
- Resume generator → `resume_versions` + WeasyPrint templates
- Live build ticker → site_settings `build_ticker` array

## Why agents come after AI core
Agents are multi-step LLM orchestration **on top of** the adapter + RAG layer. Without prompt 04, agents would call APIs ad-hoc with no tracing, no retrieval, no fallback.
