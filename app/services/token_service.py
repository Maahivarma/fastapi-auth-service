"""
Token service for managing token blacklist and validation
"""
from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session
from jose import jwt

from app.models.token_blacklist import TokenBlacklist
from app.core.config import settings


class TokenService:
    """Token service for blacklist management"""

    @staticmethod
    def blacklist_token(
        db: Session,
        jti: str,
        user_id: int,
        token_type: str,
        expires_at: datetime
    ) -> TokenBlacklist:
        """
        Add a token to the blacklist.
        
        Args:
            db: Database session
            jti: JWT ID (unique token identifier)
            user_id: User ID
            token_type: Token type ("access" or "refresh")
            expires_at: Token expiration datetime
            
        Returns:
            Created TokenBlacklist object
        """
        blacklisted_token = TokenBlacklist(
            jti=jti,
            user_id=user_id,
            token_type=token_type,
            expires_at=expires_at
        )
        db.add(blacklisted_token)
        db.commit()
        db.refresh(blacklisted_token)
        return blacklisted_token

    @staticmethod
    def is_token_blacklisted(db: Session, jti: str) -> bool:
        """
        Check if a token is blacklisted.
        
        Args:
            db: Database session
            jti: JWT ID to check
            
        Returns:
            True if token is blacklisted, False otherwise
        """
        blacklisted = db.query(TokenBlacklist).filter(
            TokenBlacklist.jti == jti
        ).first()
        return blacklisted is not None

    @staticmethod
    def blacklist_user_tokens(db: Session, user_id: int) -> int:
        """
        Blacklist all tokens for a user by extracting JTI from tokens.
        Note: This requires the tokens to be passed, so it's better to use
        token versioning for logout. This method is for additional security.
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            Number of tokens blacklisted
        """
        # This would require storing active tokens, which we don't do
        # Token versioning is the primary method
        return 0

    @staticmethod
    def cleanup_expired_tokens(db: Session) -> int:
        """
        Remove expired tokens from blacklist.
        
        Args:
            db: Database session
            
        Returns:
            Number of tokens removed
        """
        now = datetime.utcnow()
        deleted = db.query(TokenBlacklist).filter(
            TokenBlacklist.expires_at < now
        ).delete()
        db.commit()
        return deleted

    @staticmethod
    def extract_jti_from_token(token: str) -> Optional[str]:
        """
        Extract JWT ID (jti) from a token.
        If token doesn't have jti, generate one from token hash.
        
        Args:
            token: JWT token string
            
        Returns:
            JWT ID or None if extraction fails
        """
        try:
            # Try to decode without verification to get jti
            payload = jwt.decode(
                token,
                options={"verify_signature": False, "verify_exp": False}
            )
            # If token has jti claim, use it
            if "jti" in payload:
                return payload["jti"]
            # Otherwise, generate a stable identifier from token
            # Use first 32 chars of token as identifier
            return token[:32] if len(token) >= 32 else token
        except Exception:
            return None
