import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from shared.database import Base
from shared.models import User, Job, Candidate, Resume, Application, EvaluationResult

# In-memory test database fixture
@pytest.fixture(scope="function")
def db_session():
    test_engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=test_engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)

def test_create_user(db_session):
    """Verify User model creation with default role and active status."""
    user = User(
        email="recruiter@example.com",
        hashed_password="secure_hashed_password_string",
        full_name="Alex Recruiter",
        role="recruiter"
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    assert user.id is not None
    assert user.email == "recruiter@example.com"
    assert user.role == "recruiter"
    assert user.is_active is True
    assert user.created_at is not None

def test_create_job_with_json_skills(db_session):
    """Verify Job creation with JSON required_skills and default attributes."""
    job = Job(
        title="Senior Python / AI Engineer",
        department="Engineering",
        location="Remote",
        job_type="Full-time",
        experience_level="Senior",
        min_years_experience=5,
        salary_range="$140,000 - $180,000",
        description="Lead backend development using FastAPI, SQLAlchemy, and OpenAI APIs.",
        required_skills=["Python", "FastAPI", "SQLAlchemy", "PostgreSQL", "Docker"],
        nice_to_have_skills=["Kubernetes", "OpenAI", "LangChain"]
    )
    db_session.add(job)
    db_session.commit()
    db_session.refresh(job)

    assert job.id is not None
    assert job.title == "Senior Python / AI Engineer"
    assert len(job.required_skills) == 5
    assert "FastAPI" in job.required_skills
    assert job.is_active is True

def test_candidate_resume_relationship(db_session):
    """Verify Candidate to Resume one-to-many relationship."""
    candidate = Candidate(
        full_name="Rohit More",
        email="rohit@example.com",
        phone="+1234567890",
        location="San Francisco, CA",
        current_title="Full Stack Software Engineer",
        years_of_experience=4.5,
        skills=["Python", "FastAPI", "Next.js", "React", "PostgreSQL"]
    )
    db_session.add(candidate)
    db_session.commit()
    db_session.refresh(candidate)

    resume = Resume(
        candidate_id=candidate.id,
        file_name="rohit_more_resume.pdf",
        file_type="pdf",
        raw_text="Experienced Software Engineer with expertise in FastAPI and Next.js.",
        parsed_json={"skills": ["Python", "FastAPI", "Next.js"], "experience_years": 4.5},
        version=1
    )
    db_session.add(resume)
    db_session.commit()
    db_session.refresh(candidate)

    assert len(candidate.resumes) == 1
    assert candidate.resumes[0].file_name == "rohit_more_resume.pdf"
    assert candidate.resumes[0].candidate.full_name == "Rohit More"

def test_application_and_evaluation_pipeline(db_session):
    """Verify Application lifecycle and EvaluationResult scoring metrics."""
    # 1. Create Job
    job = Job(
        title="Full Stack Engineer",
        description="Looking for Python + React engineers",
        required_skills=["Python", "React"]
    )
    # 2. Create Candidate & Resume
    candidate = Candidate(
        full_name="Jane Doe",
        email="jane@example.com",
        years_of_experience=3.0,
        skills=["Python", "React", "Docker"]
    )
    db_session.add_all([job, candidate])
    db_session.commit()

    resume = Resume(
        candidate_id=candidate.id,
        file_name="jane_doe_resume.pdf",
        raw_text="Jane Doe Python React Engineer resume text"
    )
    db_session.add(resume)
    db_session.commit()

    # 3. Create Application
    app_record = Application(
        job_id=job.id,
        candidate_id=candidate.id,
        resume_id=resume.id,
        status="SCREENING",
        overall_match_score=88.5
    )
    db_session.add(app_record)

    # 4. Create Evaluation Result
    eval_result = EvaluationResult(
        resume_id=resume.id,
        job_id=job.id,
        overall_score=88.5,
        ats_score=92.0,
        semantic_similarity=85.0,
        keyword_match_rate=90.0,
        format_score=95.0,
        experience_fit_score=85.0,
        matching_keywords=["Python", "React"],
        missing_keywords=[],
        ai_recommendations=["Add metrics to frontend project bullet points."]
    )
    db_session.add(eval_result)
    db_session.commit()

    # Verify retrieval
    db_session.refresh(job)
    assert len(job.applications) == 1
    assert job.applications[0].candidate.full_name == "Jane Doe"
    assert job.applications[0].status == "SCREENING"

    assert len(job.evaluations) == 1
    assert job.evaluations[0].ats_score == 92.0
    assert "Python" in job.evaluations[0].matching_keywords

def test_cascade_delete_job(db_session):
    """Verify that deleting a Job cascades and removes its Applications and EvaluationResults."""
    job = Job(title="DevOps Engineer", description="Docker Kubernetes CI/CD")
    candidate = Candidate(full_name="Bob Smith", email="bob@example.com")
    db_session.add_all([job, candidate])
    db_session.commit()

    resume = Resume(candidate_id=candidate.id, file_name="bob.pdf", raw_text="Bob DevOps resume")
    db_session.add(resume)
    db_session.commit()

    app_record = Application(job_id=job.id, candidate_id=candidate.id, resume_id=resume.id)
    eval_result = EvaluationResult(resume_id=resume.id, job_id=job.id, overall_score=75.0)
    db_session.add_all([app_record, eval_result])
    db_session.commit()

    # Verify records exist
    assert db_session.query(Application).count() == 1
    assert db_session.query(EvaluationResult).count() == 1

    # Delete Job
    db_session.delete(job)
    db_session.commit()

    # Verify cascade delete executed
    assert db_session.query(Job).count() == 0
    assert db_session.query(Application).count() == 0
    assert db_session.query(EvaluationResult).count() == 0
    # Candidate and Resume should remain intact
    assert db_session.query(Candidate).count() == 1
    assert db_session.query(Resume).count() == 1
