"""
Database configuration and session management.
Handles SQLAlchemy setup, connection pooling, and table creation.
"""

from sqlalchemy import create_engine, inspect, event
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from sqlalchemy.pool import StaticPool, NullPool
from app.core.config import settings
from app.core.logging import logger
from typing import Generator
from sqlalchemy.orm import Session


# Base class for all ORM models
Base = declarative_base()


# ============================================================================
# Database Engine Creation
# ============================================================================


def create_db_engine():
    """Create SQLAlchemy engine with appropriate configuration."""
    
    engine_kwargs = {
        "echo": settings.DEBUG,
        "pool_pre_ping": True,  # Test connections before using
    }
    
    if settings.is_sqlite:
        # SQLite configuration
        engine_kwargs.update({
            "connect_args": {"check_same_thread": False},
            "poolclass": StaticPool,
        })
        logger.info(f"Using SQLite database: {settings.DATABASE_URL}")
    else:
        # PostgreSQL configuration
        engine_kwargs.update({
            "pool_size": 20,
            "max_overflow": 40,
            "pool_recycle": 3600,
            "pool_pre_ping": True,
        })
        logger.info(f"Using PostgreSQL database: {settings.DATABASE_URL}")
    
    engine = create_engine(settings.DATABASE_URL, **engine_kwargs)
    
    # Enable foreign key support for SQLite
    if settings.is_sqlite:
        @event.listens_for(engine, "connect")
        def set_sqlite_pragma(dbapi_conn, connection_record):
            cursor = dbapi_conn.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()
    
    return engine


# Create engine instance
engine = create_db_engine()

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False
)


# ============================================================================
# Dependency Injection
# ============================================================================


def get_db() -> Generator[Session, None, None]:
    """
    Dependency injection function for database session.
    Yields a session and ensures cleanup after use.
    
    Yields:
        SQLAlchemy Session instance
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ============================================================================
# Table Management
# ============================================================================


def create_all_tables():
    """Create all database tables defined in models."""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")
        raise


def drop_all_tables():
    """Drop all database tables (use with caution)."""
    try:
        Base.metadata.drop_all(bind=engine)
        logger.warning("All database tables dropped")
    except Exception as e:
        logger.error(f"Error dropping database tables: {e}")
        raise


def table_exists(table_name: str) -> bool:
    """Check if a table exists in the database."""
    inspector = inspect(engine)
    return table_name in inspector.get_table_names()


def reset_database():
    """Drop and recreate all tables (development only)."""
    logger.warning("Resetting database...")
    drop_all_tables()
    create_all_tables()
    logger.info("Database reset complete")
