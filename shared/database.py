import os
from typing import Generator
from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from shared.config import settings

# Determine database driver & configuration
db_url = settings.DATABASE_URL
connect_args = {}
engine_kwargs = {
    "pool_pre_ping": True, # Automatically test connections before checkout to prevent stale connections
}

if db_url.startswith("sqlite"):
    connect_args["check_same_thread"] = False
else:
    # PostgreSQL connection pool settings for high-concurrency SaaS workloads
    engine_kwargs.update({
        "pool_size": settings.DB_POOL_SIZE,
        "max_overflow": settings.DB_MAX_OVERFLOW,
        "pool_recycle": 1800, # Recycle connections after 30 minutes
        "pool_timeout": 30
    })

engine = create_engine(
    db_url,
    connect_args=connect_args,
    **engine_kwargs
)

# Enable foreign key enforcement for SQLite in test environments
if db_url.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Declarative Base for ORM models
Base = declarative_base()

def get_db() -> Generator[Session, None, None]:
    """
    FastAPI Dependency that provides a database session per request
    and guarantees proper closure upon request completion.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Create all registered database tables (used for migrations and local setup)."""
    Base.metadata.create_all(bind=engine)
