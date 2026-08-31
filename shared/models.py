from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from shared.database import Base

def get_utc_now():
    return datetime.now(timezone.utc)

class User(Base):
    """
    User entity representing system administrators, recruiters, and hiring managers.
    Supports Role-Based Access Control (RBAC).
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), default="recruiter", nullable=False) # admin, recruiter, hiring_manager
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=get_utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=get_utc_now, onupdate=get_utc_now, nullable=False)

    def __repr__(self):
        return f"<User id={self.id} email='{self.email}' role='{self.role}'>"

class Job(Base):
    """
    Job vacancy posting entity containing requirements, skill tags, and recruiter settings.
    """
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), index=True, nullable=False)
    department = Column(String(100), default="Engineering", nullable=False)
    location = Column(String(100), default="Remote", nullable=False)
    job_type = Column(String(50), default="Full-time", nullable=False) # Full-time, Contract, Part-time, Internship
    experience_level = Column(String(50), default="Mid-Senior", nullable=False) # Junior, Mid, Senior, Lead
    min_years_experience = Column(Integer, default=3, nullable=False)
    salary_range = Column(String(100), default="$120,000 - $160,000", nullable=False)
    description = Column(Text, nullable=False)
    required_skills = Column(JSON, default=list, nullable=False) # e.g. ["Python", "FastAPI", "PostgreSQL", "Docker"]
    nice_to_have_skills = Column(JSON, default=list, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=get_utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=get_utc_now, onupdate=get_utc_now, nullable=False)

    # Relationships with cascade delete
    applications = relationship("Application", back_populates="job", cascade="all, delete-orphan")
    evaluations = relationship("EvaluationResult", back_populates="job", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Job id={self.id} title='{self.title}' department='{self.department}'>"

class Candidate(Base):
    """
    Candidate entity representing job applicants, contact details, and extracted skill profiles.
    """
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False, index=True)
    email = Column(String(255), index=True, nullable=False)
    phone = Column(String(50), nullable=True)
    location = Column(String(100), nullable=True)
    linkedin_url = Column(String(255), nullable=True)
    github_url = Column(String(255), nullable=True)
    current_title = Column(String(255), nullable=True)
    years_of_experience = Column(Float, default=0.0, nullable=False)
    skills = Column(JSON, default=list, nullable=False)
    education_summary = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=get_utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=get_utc_now, onupdate=get_utc_now, nullable=False)

    # Relationships
    resumes = relationship("Resume", back_populates="candidate", cascade="all, delete-orphan")
    applications = relationship("Application", back_populates="candidate", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Candidate id={self.id} name='{self.full_name}' email='{self.email}'>"

class Resume(Base):
    """
    Resume entity holding raw extracted text, parsed JSON structure, and document versions.
    """
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id", ondelete="CASCADE"), nullable=True)
    file_name = Column(String(255), nullable=False)
    file_type = Column(String(20), default="pdf", nullable=False) # pdf, docx, txt
    file_path = Column(String(500), nullable=True)
    raw_text = Column(Text, nullable=False)
    parsed_json = Column(JSON, default=dict, nullable=False)
    version = Column(Integer, default=1, nullable=False)
    created_at = Column(DateTime(timezone=True), default=get_utc_now, nullable=False)

    # Relationships
    candidate = relationship("Candidate", back_populates="resumes")
    evaluations = relationship("EvaluationResult", back_populates="resume", cascade="all, delete-orphan")
    applications = relationship("Application", back_populates="resume")

    def __repr__(self):
        return f"<Resume id={self.id} file='{self.file_name}' version={self.version}>"

class Application(Base):
    """
    Application entity linking Candidates to Jobs with pipeline tracking status.
    """
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    candidate_id = Column(Integer, ForeignKey("candidates.id", ondelete="CASCADE"), nullable=False)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True)
    status = Column(String(50), default="APPLIED", nullable=False) # APPLIED, SCREENING, SHORTLISTED, INTERVIEW, OFFER, REJECTED
    overall_match_score = Column(Float, default=0.0, nullable=False)
    notes = Column(Text, nullable=True)
    applied_at = Column(DateTime(timezone=True), default=get_utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=get_utc_now, onupdate=get_utc_now, nullable=False)

    # Relationships
    job = relationship("Job", back_populates="applications")
    candidate = relationship("Candidate", back_populates="applications")
    resume = relationship("Resume", back_populates="applications")

    def __repr__(self):
        return f"<Application id={self.id} candidate_id={self.candidate_id} job_id={self.job_id} status='{self.status}'>"

class EvaluationResult(Base):
    """
    EvaluationResult entity storing multi-factor ATS metrics, semantic similarity,
    keyword gap matrices, and AI recommendation suggestions.
    """
    __tablename__ = "evaluation_results"

    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    
    overall_score = Column(Float, default=0.0, nullable=False) # 0 - 100
    ats_score = Column(Float, default=0.0, nullable=False) # 0 - 100
    semantic_similarity = Column(Float, default=0.0, nullable=False) # 0 - 100
    keyword_match_rate = Column(Float, default=0.0, nullable=False) # 0 - 100
    format_score = Column(Float, default=0.0, nullable=False) # 0 - 100
    experience_fit_score = Column(Float, default=0.0, nullable=False) # 0 - 100
    
    matching_keywords = Column(JSON, default=list, nullable=False)
    missing_keywords = Column(JSON, default=list, nullable=False)
    section_breakdown = Column(JSON, default=dict, nullable=False)
    ai_recommendations = Column(JSON, default=list, nullable=False)
    bullet_improvements = Column(JSON, default=list, nullable=False)
    
    created_at = Column(DateTime(timezone=True), default=get_utc_now, nullable=False)

    # Relationships
    resume = relationship("Resume", back_populates="evaluations")
    job = relationship("Job", back_populates="evaluations")

    def __repr__(self):
        return f"<EvaluationResult id={self.id} resume_id={self.resume_id} overall_score={self.overall_score}>"
