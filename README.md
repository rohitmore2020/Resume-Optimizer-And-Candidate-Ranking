# RankForge

RankForge is an AI-native applicant-tracking and candidate-intelligence platform. It helps candidates understand and improve ATS compatibility, while giving recruiters transparent, ranked candidate shortlists.

## Project status

The project is in Phase 2: monorepo and infrastructure setup. It includes a FastAPI health service, a Next.js placeholder app, Docker Compose, and CI; product features begin in later phases.

## Documentation

- [Product requirements](docs/prd.md)
- [Architecture overview](docs/architecture-overview.md)
- [Database ER diagram](docs/er-diagram.md)
- [OpenAPI contract](docs/api-contract.yaml)
- [Architecture decision records](docs/adr/)
- [Phase tracker](docs/phase-tracker.md)
- [Interview guide](docs/interview-guide.md)

## Principles

- Start as a modular monolith and split only when measured scale requires it.
- Design APIs contract-first and secure non-auth endpoints by default.
- Keep AI-related work asynchronous, observable, and explainable.
- Preserve tenant isolation, auditability, and deletion support from the outset.

## License

This project is licensed under the [MIT License](LICENSE).
