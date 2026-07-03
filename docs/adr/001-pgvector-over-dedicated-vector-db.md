# ADR 001: pgvector over dedicated vector DB

## Context
RAG requires vector similarity search. Dedicated vector databases (Pinecone, Weaviate) add operational cost and another system to manage.

## Decision
Store embeddings in Neon Postgres via pgvector extension, same DB as relational content.

## Consequences
- **Pros:** One database, transactional consistency, simpler ops, free tier on Neon
- **Cons:** Less specialized than purpose-built vector DBs at massive scale
- **Code:** `backend/app/models/chunk.py`, migration `002_full_schema.py`
