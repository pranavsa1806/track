"""Database connection utilities for the Railway Track Inspection backend."""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Pull DATABASE_URL from environment; default to a local PostgreSQL placeholder.
# For quick local testing without Postgres, developers can set DATABASE_URL to
# a SQLite file path (e.g., sqlite:///./railway.db).
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:12345678@localhost:5432/railway_inspection",
)

# echo=True can be toggled during debugging to view generated SQL.
engine = create_engine(DATABASE_URL, echo=False, future=True)

# Session factory used across the app.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)

# Base class for model declarations.
Base = declarative_base()


def get_db():
    """FastAPI dependency to provide a scoped database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
