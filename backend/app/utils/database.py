"""
Database Utility - Database connection and session management
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from contextlib import contextmanager
from typing import Generator

from ..config import settings
from .logger import setup_logger

logger = setup_logger(__name__)

# Create database engine
engine = create_engine(
    settings.DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    echo=settings.DEBUG
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()

def get_db_session() -> Session:
    """Get a new database session"""
    return SessionLocal()

@contextmanager
def get_db_context() -> Generator[Session, None, None]:
    """Context manager for database sessions"""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def init_db():
    """Initialize database - create all tables"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")
        raise

def get_db_status() -> dict:
    """Check database connection status"""
    try:
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
        return {
            'connected': True,
            'database': settings.DB_NAME,
            'host': settings.DB_HOST,
            'port': settings.DB_PORT
        }
    except Exception as e:
        return {
            'connected': False,
            'error': str(e)
        }