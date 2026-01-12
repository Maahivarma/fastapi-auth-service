"""
Database utility functions
"""
from sqlalchemy.orm import Session
from app.database.base import engine, Base
from app.core.config import settings


def init_db():
    """
    Initialize database by creating all tables.
    This should be called once to set up the database schema.
    """
    Base.metadata.create_all(bind=engine)
    print(f"Database initialized successfully!")
    print(f"Database URL: {settings.DATABASE_URL}")


def reset_db():
    """
    Reset database by dropping all tables and recreating them.
    WARNING: This will delete all data!
    """
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("Database reset successfully!")


def check_db_connection(db: Session) -> bool:
    """
    Check if database connection is working.
    Returns True if connection is successful, False otherwise.
    """
    try:
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        return True
    except Exception as e:
        print(f"Database connection error: {e}")
        return False
