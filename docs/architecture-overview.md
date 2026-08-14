# Architecture Overview

## System context

```text
Next.js frontend (candidate / recruiter / admin UI)
        | HTTPS / REST (OpenAPI)
Nginx / API gateway
        |
FastAPI modular monolith: auth | resumes | jobs | scoring | ranking | AI | notifications | analytics | admin
        |                                  |
PostgreSQL + pgvector                    Redis + Celery broker
                                           |
                                  Celery workers
                         parsing → embeddings → scoring → ranking → rewrite/RAG
                                           |
                                    OpenAI API / LLM
```

Raw resume files are stored in S3 or Cloudinary. Prometheus/Grafana provides metrics, Sentry captures errors, and structured logs can flow to ELK or Loki.

## Module boundaries

The MVP is a modular monolith with clean layers inside each module: routers, schemas, repositories, and services. Modules map directly to possible future services.

1. **Auth & Identity:** users, organizations, roles, JWTs, and RBAC policies.
2. **Resume:** upload, storage pointer, parsing orchestration, and versioning.
3. **Job Description:** ingestion, parsing, and embedding triggers.
4. **Scoring:** ATS rules and keyword-gap analysis.
5. **Ranking:** semantic similarity, future hybrid retrieval, and explainable composition.
6. **AI Generation:** LLM rewriting, RAG assistant, prompts, and prompt versions.
7. **Notification:** in-app/email events.
8. **Analytics & Audit:** event/audit logging and usage dashboards.
9. **Admin:** user management and monitoring surface.

## Security and tenancy

Roles are candidate, recruiter, and admin. Every protected request requires a bearer token; authorization must enforce role and organization scope. Candidate data access, score/ranking access, and administrative actions require audit records. The system must support full candidate data erasure.

## Scalability posture

The API is stateless and scales horizontally. Parsing, embedding, scoring, and LLM work are asynchronous. Architecture decisions and their measurable revisit triggers are maintained in the [ADRs](adr/).
