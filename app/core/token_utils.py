"""
JWT Token utility functions for common token operations
"""
from typing import Optional, Dict, Any, Tuple
from datetime import datetime, timedelta

from app.core.security import (
    verify_token,
    verify_access_token,
    verify_refresh_token,
    get_token_expiration,
    get_token_issued_at,
    is_token_expired,
    get_token_payload
)
from app.core.config import settings


def get_token_info(token: str) -> Dict[str, Any]:
    """
    Get comprehensive information about a token.
    
    Args:
        token: JWT token string
        
    Returns:
        Dictionary containing token information:
        - is_valid: bool
        - type: str (access/refresh)
        - user_id: Optional[int]
        - email: Optional[str]
        - role: Optional[str]
        - issued_at: Optional[datetime]
        - expires_at: Optional[datetime]
        - is_expired: bool
        - error: Optional[str]
    """
    info = {
        "is_valid": False,
        "type": None,
        "user_id": None,
        "email": None,
        "role": None,
        "issued_at": None,
        "expires_at": None,
        "is_expired": True,
        "error": None
    }
    
    # Try to verify the token
    is_valid, payload, error = verify_token(token)
    info["is_valid"] = is_valid
    info["error"] = error
    
    if payload:
        info["type"] = payload.get("type")
        info["user_id"] = payload.get("sub")
        info["email"] = payload.get("email")
        info["role"] = payload.get("role")
        info["issued_at"] = get_token_issued_at(token)
        info["expires_at"] = get_token_expiration(token)
        info["is_expired"] = is_token_expired(token)
    
    return info


def validate_token_for_user(token: str, expected_user_id: int) -> Tuple[bool, Optional[str]]:
    """
    Validate that a token belongs to a specific user.
    
    Args:
        token: JWT token string
        expected_user_id: Expected user ID
        
    Returns:
        Tuple of (is_valid: bool, error_message: Optional[str])
    """
    is_valid, payload, error = verify_access_token(token)
    if not is_valid:
        return False, error or "Invalid token"
    
    user_id = payload.get("sub")
    if user_id != expected_user_id:
        return False, "Token does not belong to this user"
    
    return True, None


def get_token_ttl(token: str) -> Optional[timedelta]:
    """
    Get time-to-live (TTL) for a token.
    
    Args:
        token: JWT token string
        
    Returns:
        TimeDelta until expiration, or None if token is invalid/expired
    """
    expires_at = get_token_expiration(token)
    if not expires_at:
        return None
    
    now = datetime.utcnow()
    if expires_at <= now:
        return timedelta(0)
    
    return expires_at - now
