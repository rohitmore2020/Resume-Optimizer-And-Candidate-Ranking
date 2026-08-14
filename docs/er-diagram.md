# Database ER Diagram

This is the frozen conceptual schema from Phase 0. Migrations begin in Phase 4.

```text
users (id, email, password_hash, role, org_id, created_at)
   |
   ├── candidates (user_id FK, phone, location, ...)
   ├── recruiters (user_id FK, org_id FK, title, ...)
   |
organizations (id, name, tier, created_at)

resumes (id, candidate_id FK, raw_file_url, parsed_json, status, created_at)
resume_versions (id, resume_id FK, version_no, content_json, diff_from_prev, created_at)

jobs (id, org_id FK, recruiter_id FK, title, jd_raw_text, jd_parsed_json, created_at)
job_embeddings (id, job_id FK, embedding VECTOR, model_version)
resume_embeddings (id, resume_version_id FK, embedding VECTOR, model_version)

scores (id, resume_version_id FK, job_id FK, ats_score, semantic_score,
        skills_score, experience_score, education_score, composite_score, explanation_json)

audit_logs (id, actor_id FK, action, entity_type, entity_id, metadata_json, created_at)
notifications (id, user_id FK, type, payload_json, read_at, created_at)
ai_usage_logs (id, org_id FK, endpoint, tokens_used, cost_usd, created_at)
```

## Relationships

- Users have a one-to-one candidate or recruiter profile.
- Candidates have many resumes; resumes have many resume versions.
- Organizations have many jobs.
- Resume versions and jobs have a many-to-many scoring relationship through `scores`.
- Job and resume embeddings have a one-to-one relationship with their parent entity.
