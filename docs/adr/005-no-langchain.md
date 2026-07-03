# ADR 005: No LangChain / LlamaIndex

## Context
RAG tutorials default to LangChain. Using a framework teaches the framework, not retrieval.

## Decision
Build chunk → embed → hybrid retrieve → answer from scratch in `app/services/rag/`.

## Consequences
- **Pros:** Full understanding of every step; no black-box abstractions
- **Cons:** More code to maintain
- **Code:** `backend/app/services/rag/chunker.py`, `ingest.py`, `retrieve.py`
