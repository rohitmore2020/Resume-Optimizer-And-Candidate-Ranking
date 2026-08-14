# RankForge — Product Requirements Document

## Product name

**Working title:** RankForge — AI-Native ATS & Candidate Intelligence Platform

## Problem statement

Recruiters drown in unranked resumes; candidates don't know why they get filtered out by ATS systems. There is no single product that closes the loop: score, explain, rank, and improve — for both sides of the hiring funnel, in real time, at scale.

## Target users

- **Candidates** — job seekers who want to know their ATS score, close skill gaps, and rewrite resumes against a specific JD.
- **Recruiters** — need ranked, explainable candidate shortlists instead of manual resume screening.
- **Admins** — need visibility into system health, AI cost/usage, and platform abuse.

## Core value proposition

1. Candidates get explainable, actionable resume feedback, not just a black-box score.
2. Recruiters get ranked candidates with a transparent explanation: ATS, semantic, skills, experience, and education.
3. Both sides can use a RAG-powered assistant for natural-language questions such as “Why is Candidate A above Candidate B?” and “What is missing from my resume for this JD?”

## Success metrics

- **North Star:** recruiter time-to-shortlist reduction; target: 60% reduction.
- Candidate resume-score improvement per revision; target: 15 points on average.
- Ranking quality: NDCG@10 against recruiter-labeled ground truth.
- P95 API latency below 300 ms, excluding LLM calls; async LLM pipeline P95 below 8 seconds.
- System uptime: 99.9%.

## Non-functional requirements

- Logical multi-tenant isolation for every recruiting organization.
- Horizontally scalable stateless API layer.
- Async-first handling for parsing, embeddings, and LLM calls.
- Full audit trail for views, rankings, and scores.
- GDPR-style candidate data-erasure support.

## Feature roadmap

### MVP

- Auth and RBAC for candidate, recruiter, and admin roles.
- Resume and job-description upload and parsing into structured JSON.
- Rule- and keyword-based ATS scoring.
- Resume/JD embedding generation and pgvector storage.
- Semantic similarity ranking for a job's candidate list.
- Candidate score, keyword-gap, and basic-suggestion dashboard.
- Recruiter-ranked list and basic filters.

### V1

- Section-level LLM resume rewriting.
- Explainable ranking breakdown.
- Resume versioning and diff viewer.
- Hybrid BM25/vector candidate retrieval.
- RAG recruiter assistant.
- Celery and Redis background pipeline.
- In-app and email notifications.

### V2

- Tenant billing hooks and full isolation hardening.
- Analytics dashboards, ranking/LLM evaluation harness, and admin observability.
- Advanced search/filtering, performance hardening, security audit, load testing, and production CI/CD.

## Personas and user journeys

### Priya — Candidate

A mid-level backend engineer with three years of experience. Priya uploads a resume, selects or pastes a target JD, receives an ATS score and gap report, accepts section-level rewrite suggestions, saves a new version, downloads it, and tracks score changes.

### Raj — Recruiter

A talent partner at a 200-person startup screening 80–150 resumes per role. Raj creates a job, uploads or pastes its JD, reviews parsed and ranked candidates with score explanations, filters/searches, asks comparative questions, shortlists candidates, and exports or shares the shortlist.

### Admin — Platform Ops

An internal operator views uptime, queue depth, error rate, tenant AI usage/cost, audit logs, and flagged users or content.
