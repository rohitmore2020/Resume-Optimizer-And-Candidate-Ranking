# ADR-0004: Next.js App Router Over Pages Router

- **Status:** Accepted
- **Date:** 2026-08-14

## Context

RankForge's dashboard-heavy UI will include AI rewrite and RAG experiences. The selected frontend stack is Next.js 15.

## Decision

Use the Next.js App Router rather than the legacy Pages Router.

## Consequences

Server Components reduce dashboard client-bundle size, and built-in streaming supports AI responses. Team members must understand server/client component boundaries and the App Router conventions.

## Revisit trigger

Revisit only if a verified framework limitation blocks a critical workflow or Next.js materially changes the supported routing model.
