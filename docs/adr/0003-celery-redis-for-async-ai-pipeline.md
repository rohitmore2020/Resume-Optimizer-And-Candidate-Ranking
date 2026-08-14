# ADR-0003: Celery + Redis for the Async AI Pipeline

- **Status:** Accepted
- **Date:** 2026-08-14

## Context

Resume/JD parsing, embedding generation, scoring, ranking, and LLM work must not block request handling. The development workflow must remain fully runnable with Docker Compose and without a cloud account.

## Decision

Use Celery workers with Redis as the broker/cache for MVP asynchronous AI work.

## Consequences

Local development and deployment to Railway, Render, or AWS remain portable. The team accepts Celery worker monitoring and operations overhead in exchange for avoiding a cloud-specific managed queue at this stage.

## Revisit trigger

Revisit when worker reliability, throughput, observability, or operations cost makes a managed queue such as SQS or Cloud Tasks a materially better fit.
