# ADR-0001: Modular Monolith Over Microservices for MVP

- **Status:** Accepted
- **Date:** 2026-08-14

## Context

RankForge needs modules that can later scale independently, but the MVP is built and operated by a small team. Microservices would add network boundaries, service discovery, deployment coordination, distributed tracing, and operational overhead before those costs are justified.

## Decision

Build a modular monolith. Each domain module owns its router, schemas, repository, and service layer, with boundaries aligned to possible future services.

## Consequences

Development, local debugging, and transactional consistency are simpler. Module boundaries must remain explicit to avoid a coupled codebase. A future split will require extracting deployment, API, and data boundaries.

## Revisit trigger

Revisit when a module—especially embeddings or other workers—has materially different resource or deployment needs that require independent scaling, or when measured ownership/release contention becomes persistent.
