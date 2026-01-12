"""
Token blacklist model for immediate token invalidation
"""
from sqlalchemy import Column, Integer, String, DateTime, Index
from sqlalchemy.sql import func
from app.database.base import Base


class TokenBlacklist(Base):
    """Token blacklist model for storing invalidated tokens"""
    __tablename__ = "token_blacklist"

    id = Column(Integer, primary_key=True, index=True)
    jti = Column(String, unique=True, index=True, nullable=False)  # JWT ID (unique token identifier)
    user_id = Column(Integer, nullable=False, index=True)
    token_type = Column(String, nullable=False)  # "access" or "refresh"
    expires_at = Column(DateTime(timezone=True), nullable=False)
    blacklisted_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Composite index for efficient queries
    __table_args__ = (
        Index('idx_user_token', 'user_id', 'jti'),
    )
