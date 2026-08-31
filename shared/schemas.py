from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, EmailStr, Field

# ------------------------------------------------------------------------------
# 1. User & Authentication Schemas
# ------------------------------------------------------------------------------
class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    role: str = "recruiter" # admin, recruiter, hiring_manager

class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

# ------------------------------------------------------------------------------
# 2. Job Vacancy Schemas
# ------------------------------------------------------------------------------
class JobCreate(BaseModel):
    title: str
    department: str = "Engineering"
    location: str = "Remote"
    job_type: str = "Full-time"
    experience_level: str = "Mid-Senior"
    min_years_experience: int = 3
    salary_range: str = "$120,000 - $160,000"
    description: str
    required_skills: List[str] = Field(default_factory=list)
    nice_to_have_skills: List[str] = Field(default_factory=list)

class JobUpdate(BaseModel):
    title: Optional[str] = None
    department: Optional[str] = None
    location: Optional[str] = None
    job_type: Optional[str] = None
    experience_level: Optional[str] = None
    min_years_experience: Optional[int] = None
    salary_range: Optional[str] = None
    description: Optional[str] = None
    required_skills: Optional[List[str]] = None
    nice_to_have_skills: Optional[List[str]] = None
    is_active: Optional[bool] = None

class JobResponse(BaseModel):
    id: int
    title: str
    department: str
    location: str
    job_type: str
    experience_level: str
    min_years_experience: int
    salary_range: str
    description: str
    required_skills: List[str]
    nice_to_have_skills: List[str]
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    total_candidates: Optional[int] = 0

    class Config:
        from_attributes = True

# ------------------------------------------------------------------------------
# 3. Candidate & Resume Ingestion Schemas
# ------------------------------------------------------------------------------
class CandidateCreate(BaseModel):
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    current_title: Optional[str] = None
    years_of_experience: float = 0.0
    skills: List[str] = Field(default_factory=list)
    education_summary: Optional[str] = None

class CandidateResponse(BaseModel):
    id: int
    full_name: str
    email: str
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    current_title: Optional[str] = None
    years_of_experience: float
    skills: List[str]
    education_summary: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class WorkExperienceItem(BaseModel):
    title: str
    company: str
    duration: Optional[str] = None
    responsibilities: List[str] = Field(default_factory=list)

class EducationItem(BaseModel):
    degree: str
    institution: str
    year: Optional[str] = None

class ParsedResumeData(BaseModel):
    full_name: Optional[str] = "Candidate"
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    summary: Optional[str] = None
    skills: List[str] = Field(default_factory=list)
    experience: List[WorkExperienceItem] = Field(default_factory=list)
    education: List[EducationItem] = Field(default_factory=list)
    total_years_experience: float = 0.0
    detected_sections: List[str] = Field(default_factory=list)
    raw_text: Optional[str] = None

class ResumeResponse(BaseModel):
    id: int
    candidate_id: Optional[int] = None
    file_name: str
    file_type: str
    file_path: Optional[str] = None
    raw_text: str
    parsed_json: Dict[str, Any]
    version: int
    created_at: datetime

    class Config:
        from_attributes = True

# ------------------------------------------------------------------------------
# 4. ATS Scoring & Keyword Gap Schemas
# ------------------------------------------------------------------------------
class ATSScoreRequest(BaseModel):
    resume_text: Optional[str] = None
    resume_id: Optional[int] = None
    job_id: Optional[int] = None
    job_description: Optional[str] = None
    required_skills: List[str] = Field(default_factory=list)

class SectionScore(BaseModel):
    section_name: str
    is_present: bool
    score: float
    feedback: str

class KeywordAnalysis(BaseModel):
    matching_keywords: List[str]
    missing_keywords: List[str]
    keyword_match_rate: float # 0 - 100
    density_score: float

class ATSScoreResponse(BaseModel):
    ats_score: float # 0 - 100
    format_score: float
    content_score: float
    keyword_score: float
    quantifiable_metrics_score: float
    sections: List[SectionScore]
    keywords: KeywordAnalysis
    summary_verdict: str
    key_strengths: List[str]
    critical_issues: List[str]

# ------------------------------------------------------------------------------
# 5. Candidate Semantic Ranking Schemas
# ------------------------------------------------------------------------------
class CandidateRankItem(BaseModel):
    candidate_id: int
    candidate_name: str
    email: str
    current_title: Optional[str] = None
    years_experience: float
    overall_match_score: float # 0 - 100
    semantic_similarity: float # 0 - 100
    ats_score: float # 0 - 100
    experience_fit_score: float # 0 - 100
    matched_skills: List[str]
    missing_skills: List[str]
    application_status: str
    application_id: Optional[int] = None

class CandidateRankRequest(BaseModel):
    job_id: int
    min_score: Optional[float] = 0.0

class CandidateRankResponse(BaseModel):
    job_id: int
    job_title: str
    total_candidates: int
    ranked_candidates: List[CandidateRankItem]

# ------------------------------------------------------------------------------
# 6. AI Resume Recommendation Schemas
# ------------------------------------------------------------------------------
class BulletImprovement(BaseModel):
    original: str
    improved: str
    rationale: str
    impact_factor: str

class AIRecommendationRequest(BaseModel):
    resume_text: str
    job_description: str
    target_role: Optional[str] = None

class AIRecommendationResponse(BaseModel):
    overall_assessment: str
    priority_action_items: List[str]
    missing_keyword_injections: List[Dict[str, str]]
    bullet_point_improvements: List[BulletImprovement]
    tailored_professional_summary: str
    ats_optimization_tips: List[str]

# ------------------------------------------------------------------------------
# 7. Application Pipeline & Workflow Schemas
# ------------------------------------------------------------------------------
class ApplicationCreate(BaseModel):
    job_id: int
    candidate_id: int
    resume_id: Optional[int] = None
    notes: Optional[str] = None

class ApplicationUpdateStatus(BaseModel):
    status: str # APPLIED, SCREENING, SHORTLISTED, INTERVIEW, OFFER, REJECTED
    notes: Optional[str] = None

class ApplicationResponse(BaseModel):
    id: int
    job_id: int
    candidate_id: int
    resume_id: Optional[int] = None
    status: str
    overall_match_score: float
    notes: Optional[str] = None
    applied_at: datetime
    updated_at: Optional[datetime] = None
    candidate_name: Optional[str] = None
    candidate_email: Optional[str] = None
    job_title: Optional[str] = None

    class Config:
        from_attributes = True

# ------------------------------------------------------------------------------
# 8. Recruiter Analytics Schemas
# ------------------------------------------------------------------------------
class DashboardMetrics(BaseModel):
    total_jobs: int
    active_jobs: int
    total_candidates: int
    average_ats_score: float
    shortlisted_candidates: int
    interview_stage_candidates: int
    offers_extended: int
    total_resumes_processed: int

class PipelineStageCount(BaseModel):
    stage: str
    count: int
    percentage: float

class SkillFrequencyItem(BaseModel):
    skill: str
    demand_count: int
    candidate_match_count: int

class DashboardOverviewResponse(BaseModel):
    metrics: DashboardMetrics
    pipeline_distribution: List[PipelineStageCount]
    top_demanded_skills: List[SkillFrequencyItem]
    recent_applications: List[ApplicationResponse]
