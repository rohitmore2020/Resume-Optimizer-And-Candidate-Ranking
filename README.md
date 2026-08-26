# AI Resume Optimizer & Candidate Ranking Platform

A full-stack SaaS hiring platform that helps recruiters analyze resumes against job descriptions, evaluate ATS compatibility, rank candidates using semantic similarity, and generate actionable resume improvement suggestions.

## Overview

The platform brings resume optimization and candidate evaluation into a single workflow.

It supports:

- Resume uploads and processing
- Job management
- Resume-to-job matching
- ATS-based resume evaluation
- Semantic candidate ranking
- AI-powered resume enhancement suggestions
- Keyword-gap detection
- ATS optimization recommendations
- Application tracking
- Recruiter analytics
- Resume version history
- Role-based recruiter access

## Key Features

### 1. Resume Analysis

Uploaded resumes are processed through backend services that extract relevant information and evaluate the resume against a target job description.

### 2. ATS Evaluation

The platform evaluates resumes using ATS-oriented criteria and identifies areas that may reduce compatibility with automated applicant tracking systems.

### 3. Semantic Candidate Ranking

Candidates are ranked using embedding-based semantic similarity, allowing the system to compare the meaning and relevance of resume content against job requirements rather than relying only on exact keyword matches.

### 4. AI Resume Optimization

The OpenAI API is integrated to:

- Generate resume enhancement suggestions
- Identify keyword gaps
- Provide ATS optimization recommendations

### 5. Recruiter Dashboard

Recruiters can manage jobs, track applications, review candidates, and access analytics through the platform.

### 6. Resume Version History

Resume versions are stored so recruiters can maintain and review different versions associated with candidates.

## Architecture

The backend is organized as independently deployable FastAPI services.

```text
                    ┌──────────────────────┐
                    │      Next.js UI       │
                    │   Recruiter Dashboard │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │     RESTful APIs      │
                    │       FastAPI        │
                    └──────────┬───────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                │
              ▼                ▼                ▼
       ┌─────────────┐  ┌─────────────┐  ┌─────────────┐
       │   Resume    │  │     ATS     │  │ Candidate   │
       │   Parsing   │  │   Scoring   │  │   Ranking   │
       └─────────────┘  └─────────────┘  └─────────────┘
              │                │                │
              └────────────────┼────────────────┘
                               │
                ┌──────────────┼──────────────┐
                ▼              ▼              ▼
          PostgreSQL         Redis        OpenAI API
          Persistent        Caching       AI Suggestions
            Data
```

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js, React.js |
| Backend | FastAPI |
| Database | PostgreSQL |
| Caching | Redis |
| AI | OpenAI API |
| Machine Learning | Embeddings / semantic similarity |
| Authentication | JWT |
| Authorization | Role-Based Access Control (RBAC) |
| APIs | REST |
| Containerization | Docker |

## Backend Services

The backend separates major responsibilities into independently deployable services:

### Resume Parsing Service

Responsible for processing uploaded resumes and extracting information required for downstream evaluation.

### ATS Scoring Service

Evaluates resumes against ATS-oriented criteria and contributes to the overall resume assessment.

### Embedding & Candidate Ranking Service

Uses embeddings and semantic similarity to compare candidates with job requirements and support candidate ranking.

### AI Recommendation Layer

Uses the OpenAI API to generate resume enhancement recommendations, identify keyword gaps, and suggest ATS improvements.

## Data & Performance

PostgreSQL is used as the primary database for recruiter-facing application data, including job and resume-related information.

Redis caching is used to reduce API response latency and improve performance for frequently accessed data.

## Security

The platform uses:

- JWT-based authentication
- Role-Based Access Control (RBAC)
- RESTful APIs
- PostgreSQL-backed application data

These controls help ensure that authenticated users can access functionality according to their assigned roles.

## End-to-End Workflow

```text
1. Recruiter uploads a resume
              │
              ▼
2. Resume parsing
              │
              ▼
3. Resume information is processed
              │
              ▼
4. Resume is evaluated against a job description
              │
        ┌─────┴─────┐
        ▼           ▼
   ATS Scoring   Semantic Matching
        │           │
        └─────┬─────┘
              ▼
5. Candidate ranking
              │
              ▼
6. AI identifies keyword gaps
              │
              ▼
7. AI generates optimization suggestions
              │
              ▼
8. Recruiter reviews results
              │
              ▼
9. Application tracking & analytics
```

## Project Goals

The system is designed to make recruitment workflows more efficient by combining:

- Automated resume analysis
- ATS evaluation
- Semantic candidate matching
- AI-powered recommendations
- Candidate ranking
- Recruiter analytics

Instead of requiring recruiters to manually inspect every resume against every job description, the platform provides automated analysis and ranking to support faster candidate evaluation.

## Production & Deployment

The services are containerized using Docker to provide consistent and reproducible deployments.

The project was designed as a production-ready full-stack platform with independently deployable backend services, persistent database storage, caching, authentication, and recruiter-facing workflows.

## Future Enhancements

The project can be extended with additional intelligent matching and recommendation capabilities, including more advanced ranking models, richer recruiter analytics, and expanded automation across the hiring workflow.

## Author

**Rohit More**

B.Tech — Information Technology  
Shri Guru Govind Singhji Institute of Engineering and Technology, Nanded

- GitHub: https://github.com/rohitmore2020
- LinkedIn: https://linkedin.com/in/rohitmore2020
