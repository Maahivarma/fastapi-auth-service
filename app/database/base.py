"""
Database base configuration
"""
from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import Engine

from app.core.config import settings

# Determine if we're using SQLite
is_sqlite = settings.DATABASE_URL.startswith("sqlite")

# Engine configuration
engine_kwargs = {
    "echo": False,  # Set to True for SQL query logging
}

if is_sqlite:
    # SQLite-specific configuration
    engine_kwargs.update({
        "connect_args": {"check_same_thread": False},
        "pool_pre_ping": False,  # SQLite doesn't need connection pooling
    })
else:
    # PostgreSQL-specific configuration
    engine_kwargs.update({
        "pool_pre_ping": True,  # Verify connections before using
        "pool_size": 5,  # Number of connections to maintain
        "max_overflow": 10,  # Maximum number of connections beyond pool_size
    })

# Create engine
engine = create_engine(settings.DATABASE_URL, **engine_kwargs)

# Enable foreign key constraints for SQLite
if is_sqlite:
    @event.listens_for(Engine, "connect")
    def set_sqlite_pragma(dbapi_conn, connection_record):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


def get_db():
    """
    Dependency for getting database session.
    Yields a database session and ensures it's closed after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
