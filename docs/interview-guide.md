# RankForge — Phase-by-Phase Interview Guide

This is the living interview-preparation reference for RankForge. It records the questions a reviewer or interviewer is likely to ask about each completed phase, along with answers grounded in the implementation and ADRs.

## How to use this guide

- Begin with the project summary, then discuss the phase that relates to the question.
- Use the answers as talking points, not a script; mention trade-offs and measurable revisit triggers.
- Update this guide whenever a new phase or material architecture decision is completed.

## Project summary

**RankForge** is an AI-native ATS and candidate-intelligence platform. Candidates receive explainable ATS feedback and rewrite suggestions; recruiters receive transparent, ranked shortlists. The initial architecture is a modular FastAPI monolith, a Next.js frontend, PostgreSQL with pgvector, Redis/Celery for asynchronous work, and an OpenAPI-first contract.

---

## Phase 0 — Product Design

### What problem does RankForge solve?

Recruiters spend too much time manually screening unranked resumes, while candidates receive little explanation when ATS systems reject them. RankForge closes that loop by scoring, explaining, ranking, and eventually improving resumes against a job description.

### Who are the primary users?

Candidates need actionable feedback and skill-gap visibility. Recruiters need explainable shortlists rather than a black-box score. Administrators need visibility into health, AI usage, audit activity, and abuse.

### What is the North Star metric?

Recruiter time-to-shortlist reduction, with a target of 60%. Supporting metrics include candidate score improvement, NDCG@10 ranking quality, API/LLM latency, and uptime.

### How do you make candidate ranking explainable?

The planned score stores distinct ATS, semantic, skills, experience, education, and composite values plus an explanation payload. The recruiter can inspect why a candidate ranked where they did instead of trusting a single opaque percentage.

### What non-functional concerns shaped the design?

Logical tenant isolation, stateless horizontal API scaling, asynchronous AI work, auditability, and GDPR-style erasure support are planned from the start because hiring data is sensitive and AI operations can be expensive.

---

## Phase 1 — Planning and Architecture

### Why begin with ADRs instead of immediately writing APIs?

ADRs preserve the reasoning behind durable choices. They stop the team from repeatedly revisiting decisions such as monolith versus microservices and provide future contributors a dated, reviewable reference rather than tribal knowledge.

### Why choose a modular monolith over microservices for the MVP?

The MVP has a small team and no demonstrated independent scaling requirement. A modular monolith avoids premature costs such as service discovery, network failures, distributed tracing, and coordinated deployments, while preserving code boundaries that can be extracted later.

### When would you split the modular monolith into services?

When a module has materially different resource or deployment requirements—embedding workers are a likely example—or when release and ownership contention becomes persistent. The decision should be driven by measurements, not by an assumption that microservices are automatically more scalable.

### Why PostgreSQL with pgvector instead of Pinecone or Qdrant?

PostgreSQL keeps relational hiring records and embeddings in one operational system and supports transactional consistency. pgvector HNSW indexes are appropriate for the MVP's expected scale, roughly below one million vectors. A dedicated vector database becomes worth reconsidering if P95 retrieval latency, capacity, or specialized retrieval needs exceed those limits.

### Why Celery and Redis for the AI pipeline?

Parsing, embeddings, scoring, and LLM operations are slow enough that they must not block API requests. Celery and Redis run locally through Docker Compose without requiring a cloud account and remain portable to common hosts. The trade-off is worker operations overhead, which is acceptable at MVP scale.

### Why use the Next.js App Router?

It supports Server Components for smaller dashboard client bundles and streaming responses for later rewrite and RAG experiences. It is also the current routing architecture for the selected Next.js 15 frontend.

### How do frontend and backend stay aligned before implementation?

The repository has an OpenAPI 3.1 contract skeleton. Every Phase 0 endpoint is present, non-auth operations inherit bearer-token security, and future request/response schemas can be added incrementally and generated into shared TypeScript types.

### How did you keep security visible during the planning phase?

The contract marks every non-auth endpoint as bearer-authenticated from the outset. The architecture document defines candidate, recruiter, and admin roles, organization scoping, audit expectations, and data-erasure requirements before implementation begins.

---

## Phase 2 — Monorepo, Containers, and CI

### What happens when a developer runs `docker compose up --build`?

Compose builds and starts a Next.js web container, FastAPI API container, PostgreSQL with pgvector, Redis, and a separate Celery worker on one internal network. The API waits for healthy PostgreSQL and Redis services, and is available at port 8000; the web app is available at port 3000.

### Why use one root Compose file?

A single command gives every contributor the same complete local environment. It reduces onboarding friction and mirrors the eventual separation of API, web, database, cache, and worker processes without requiring multiple compose projects.

### Why are API and web containers multi-stage builds?

The build stage contains the tooling and dependencies needed to compile/install the application. The runtime stage copies only the required runtime artifacts, yielding smaller images with less attack surface and fewer unnecessary development dependencies.

### What does `/health` verify?

It performs a real `SELECT 1` against PostgreSQL and a real Redis `PING`. It returns `status: ok` only when both are connected; otherwise it returns HTTP 503 with the failing dependency status. This makes it useful for readiness checks rather than a superficial process-alive check.

### Why is the Celery worker a separate container instead of a background thread in FastAPI?

AI and parsing workloads can be slow, bursty, and CPU/network intensive. Keeping them out of the API process protects request latency and allows workers to scale independently without changing the API service.

### How is the API configured safely across environments?

Pydantic Settings reads environment variables for database and Redis/Celery URLs. `.env.example` documents every setting while `.env*` is ignored by Git, so secrets do not belong in source control. Compose provides safe development defaults and permits local overrides.

### What does the CI pipeline enforce?

API CI installs dependencies, runs Ruff, strict mypy, pytest against real PostgreSQL and Redis service containers, and builds the API image. Web CI runs ESLint, TypeScript checking, a Next.js production build, and the web image build. The API and web jobs run independently in parallel.

### Why did you add an empty Alembic baseline before defining tables?

It establishes migration history and the migration workflow before Phase 4 introduces real schema changes. Future tables can be added as explicit, reviewable migrations instead of introducing migration infrastructure at the same time as data-model changes.

### How do you keep dependencies current and secure?

Dependabot is configured for Python, npm, and GitHub Actions updates. Images use explicit version tags rather than `latest`, and the web dependency was pinned to a patched Next.js 15 release during setup.

### What verification was completed in this phase?

The Compose configuration parses successfully; Python source compilation succeeds; and the web app passes ESLint, strict TypeScript checking, and a Next.js production build. The health test is designed to run in Compose/CI against live PostgreSQL and Redis—not mocks.

---

## Phase 3 — Authentication and RBAC

### What is the difference between authentication and authorization in RankForge?

Authentication verifies identity through registration or login. Authorization determines what that identity may do through reusable FastAPI dependencies that load the current user and enforce roles before a route handler runs.

### Why use a short-lived access token and a refresh token?

The 15-minute access token limits the impact of a leaked bearer token and remains cheap to verify. The longer-lived refresh token is stored in an httpOnly cookie and tracked in Redis, allowing logout or incident response to revoke it before expiry.

### How is cross-organization access prevented?

Organization identity is derived from the signed token and loaded current user, never trusted from a request field. `require_org_match` denies a non-admin user whose organization differs from the protected resource's organization; repositories will apply the same scope to queries.

### Why can’t an admin register through the public endpoint?

Admin is the highest-privilege role. Public registration explicitly rejects it, so elevation is a deliberate operational action rather than an accidental or hostile request.

### How are passwords and login attempts protected?

Passwords are hashed with Argon2 through `pwdlib`; only a one-way hash is stored. Login errors are generic to avoid user enumeration. Redis applies a TTL-based per-IP-and-email login limit and returns HTTP 429 once the configured threshold is exceeded.

### What is the RBAC implementation pattern?

`get_current_user` validates the bearer token and loads an active user. `require_role(Role.RECRUITER, Role.ADMIN)` is a dependency factory that declaratively protects routes and returns HTTP 403 for authenticated users lacking permission.

---

## Questions to prepare after future phases

For every new phase, add questions covering:

- The user problem solved and why this phase was sequenced here.
- The request/data flow and key implementation choices.
- Authentication, authorization, tenancy, validation, and audit implications.
- Failure modes, performance constraints, testing strategy, and observability.
- Alternatives considered and the trigger for revisiting the chosen design.
