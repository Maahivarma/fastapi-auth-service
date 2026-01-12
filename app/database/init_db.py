"""
Database initialization script
Run this script to initialize the database tables.
"""
from app.database.utils import init_db
from app.models import user, role, token_blacklist  # noqa: F401 - Import models to register them


if __name__ == "__main__":
    init_db()
