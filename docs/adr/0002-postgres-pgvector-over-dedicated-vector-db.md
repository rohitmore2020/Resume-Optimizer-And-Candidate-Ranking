# ADR-0002: PostgreSQL + pgvector Over a Dedicated Vector Database for MVP

- **Status:** Accepted
- **Date:** 2026-08-14

## Context

RankForge stores relational hiring data alongside resume and job embeddings. A dedicated vector database such as Qdrant or Pinecone adds infrastructure and consistency concerns at MVP scale.

## Decision

Use PostgreSQL with pgvector and HNSW indexing for resume and job embeddings.

## Consequences

The platform has fewer moving parts and can maintain transactional consistency between relational records and vectors. This is expected to be sufficient below roughly one million vectors. A dedicated vector store may offer stronger specialized performance and operational features at larger scale.

## Revisit trigger

Revisit when P95 vector-query latency exceeds the platform target at observed scale, or when capacity, index-build cost, or retrieval features exceed pgvector's practical limits.
