"""
Security utilities for authentication and authorization
"""
import re
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, Tuple
from jose import JWTError, jwt, ExpiredSignatureError
from passlib.context import CryptContext

from app.core.config import settings

# Configure password hashing context with bcrypt
# rounds: Number of bcrypt rounds (higher = more secure but slower)
# Default is 12 rounds, which is a good balance between security and performance
# Can be configured via BCRYPT_ROUNDS in settings
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=getattr(settings, "BCRYPT_ROUNDS", 12),
)


def get_password_hash(password: str) -> str:
    """
    Hash a password using bcrypt.
    
    Args:
        password: Plain text password to hash
        
    Returns:
        Hashed password string
        
    Raises:
        ValueError: If password is empty or None
    """
    if not password:
        raise ValueError("Password cannot be empty")
    
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hashed password.
    
    Args:
        plain_password: Plain text password to verify
        hashed_password: Hashed password to compare against
        
    Returns:
        True if password matches, False otherwise
    """
    if not plain_password or not hashed_password:
        return False
    
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception:
        # Handle any verification errors (invalid hash format, etc.)
        return False


def check_password_strength(password: str) -> Tuple[bool, str]:
    """
    Check password strength and return validation result.
    
    Requirements:
    - Minimum 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one digit
    - At least one special character
    
    Args:
        password: Password to check
        
    Returns:
        Tuple of (is_valid: bool, message: str)
    """
    if not password:
        return False, "Password cannot be empty"
    
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if len(password) > 128:
        return False, "Password must be less than 128 characters"
    
    # Check for at least one uppercase letter
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    
    # Check for at least one lowercase letter
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    
    # Check for at least one digit
    if not re.search(r'\d', password):
        return False, "Password must contain at least one digit"
    
    # Check for at least one special character
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False, "Password must contain at least one special character"
    
    return True, "Password is strong"


def needs_rehash(hashed_password: str) -> bool:
    """
    Check if a password hash needs to be rehashed (e.g., due to updated rounds).
    
    Args:
        hashed_password: Existing password hash
        
    Returns:
        True if password should be rehashed, False otherwise
    """
    try:
        return pwd_context.needs_update(hashed_password)
    except Exception:
        return False


def rehash_password(plain_password: str, old_hash: str) -> Optional[str]:
    """
    Rehash a password if the old hash is outdated.
    
    Args:
        plain_password: Plain text password
        old_hash: Old password hash
        
    Returns:
        New hash if rehashing was needed, None otherwise
    """
    if needs_rehash(old_hash):
        return get_password_hash(plain_password)
    return None


def create_access_token(
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None,
    token_version: Optional[int] = None
) -> str:
    """
    Create a JWT access token.
    
    Args:
        data: Dictionary containing token claims (e.g., {"sub": user_id, "email": email})
        expires_delta: Optional custom expiration time. If not provided, uses default from settings.
        token_version: Optional token version for logout invalidation
        
    Returns:
        Encoded JWT access token string
        
    Example:
        token = create_access_token(data={"sub": 1, "email": "user@example.com"}, token_version=1)
    """
    import secrets
    
    to_encode = data.copy()
    
    # Set expiration time
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    # Generate unique JWT ID (jti) for token blacklisting
    jti = secrets.token_urlsafe(32)
    
    # Add standard claims
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),  # Issued at time
        "type": "access",
        "iss": settings.PROJECT_NAME,  # Issuer
        "jti": jti,  # JWT ID for blacklisting
    })
    
    # Add token version for logout invalidation
    if token_version is not None:
        to_encode["token_version"] = token_version
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def create_refresh_token(
    data: Dict[str, Any],
    token_version: Optional[int] = None
) -> str:
    """
    Create a JWT refresh token.
    
    Args:
        data: Dictionary containing token claims (e.g., {"sub": user_id, "email": email})
        token_version: Optional token version for logout invalidation
        
    Returns:
        Encoded JWT refresh token string
        
    Example:
        token = create_refresh_token(data={"sub": 1, "email": "user@example.com"}, token_version=1)
    """
    import secrets
    
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    
    # Generate unique JWT ID (jti) for token blacklisting
    jti = secrets.token_urlsafe(32)
    
    # Add standard claims
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),  # Issued at time
        "type": "refresh",
        "iss": settings.PROJECT_NAME,  # Issuer
        "jti": jti,  # JWT ID for blacklisting
    })
    
    # Add token version for logout invalidation
    if token_version is not None:
        to_encode["token_version"] = token_version
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def decode_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Decode and verify a JWT token.
    
    Args:
        token: JWT token string to decode
        
    Returns:
        Decoded token payload as dictionary, or None if token is invalid/expired
        
    Example:
        payload = decode_token(token_string)
        if payload:
            user_id = payload.get("sub")
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
            options={"verify_signature": True, "verify_exp": True}
        )
        return payload
    except JWTError:
        return None


def verify_token(
    token: str,
    token_type: Optional[str] = None,
    token_version: Optional[int] = None
) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
    """
    Verify a JWT token and return detailed result.
    
    Args:
        token: JWT token string to verify
        token_type: Expected token type ("access" or "refresh"). If None, type is not checked.
        token_version: Expected token version. If provided, token version must match.
        
    Returns:
        Tuple of (is_valid: bool, payload: Optional[Dict], error_message: Optional[str])
        
    Example:
        is_valid, payload, error = verify_token(token, token_type="access", token_version=1)
        if is_valid:
            user_id = payload.get("sub")
    """
    if not token:
        return False, None, "Token is empty"
    
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
            options={"verify_signature": True, "verify_exp": True}
        )
        
        # Check token type if specified
        if token_type and payload.get("type") != token_type:
            return False, None, f"Invalid token type. Expected '{token_type}', got '{payload.get('type')}'"
        
        # Check token version if provided (for logout invalidation)
        if token_version is not None:
            token_version_in_payload = payload.get("token_version")
            if token_version_in_payload != token_version:
                return False, None, "Token has been invalidated. Please login again."
        
        return True, payload, None
        
    except ExpiredSignatureError:
        return False, None, "Token has expired"
    except JWTError as e:
        return False, None, f"Token verification failed: {str(e)}"
    except Exception as e:
        return False, None, f"Unexpected error: {str(e)}"


def verify_access_token(
    token: str,
    token_version: Optional[int] = None
) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
    """
    Verify an access token.
    
    Args:
        token: JWT access token string
        token_version: Expected token version. If provided, token version must match.
        
    Returns:
        Tuple of (is_valid: bool, payload: Optional[Dict], error_message: Optional[str])
    """
    return verify_token(token, token_type="access", token_version=token_version)


def verify_refresh_token(
    token: str,
    token_version: Optional[int] = None
) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
    """
    Verify a refresh token.
    
    Args:
        token: JWT refresh token string
        token_version: Expected token version. If provided, token version must match.
        
    Returns:
        Tuple of (is_valid: bool, payload: Optional[Dict], error_message: Optional[str])
    """
    return verify_token(token, token_type="refresh", token_version=token_version)


def get_token_payload(token: str) -> Optional[Dict[str, Any]]:
    """
    Get token payload without verification (for debugging/inspection only).
    WARNING: This does not verify the token signature or expiration.
    Use verify_token() or decode_token() for production use.
    
    Args:
        token: JWT token string
        
    Returns:
        Decoded payload or None if token is malformed
    """
    try:
        # Decode without verification
        payload = jwt.decode(
            token,
            options={"verify_signature": False, "verify_exp": False}
        )
        return payload
    except Exception:
        return None


def is_token_expired(token: str) -> bool:
    """
    Check if a token is expired without verifying signature.
    
    Args:
        token: JWT token string
        
    Returns:
        True if token is expired, False otherwise
    """
    payload = get_token_payload(token)
    if not payload:
        return True
    
    exp = payload.get("exp")
    if not exp:
        return True
    
    try:
        exp_datetime = datetime.fromtimestamp(exp)
        return datetime.utcnow() > exp_datetime
    except Exception:
        return True


def get_token_expiration(token: str) -> Optional[datetime]:
    """
    Get token expiration datetime.
    
    Args:
        token: JWT token string
        
    Returns:
        Expiration datetime or None if not found/invalid
    """
    payload = get_token_payload(token)
    if not payload:
        return None
    
    exp = payload.get("exp")
    if not exp:
        return None
    
    try:
        return datetime.fromtimestamp(exp)
    except Exception:
        return None


def get_token_issued_at(token: str) -> Optional[datetime]:
    """
    Get token issued at datetime.
    
    Args:
        token: JWT token string
        
    Returns:
        Issued at datetime or None if not found/invalid
    """
    payload = get_token_payload(token)
    if not payload:
        return None
    
    iat = payload.get("iat")
    if not iat:
        return None
    
    try:
        return datetime.fromtimestamp(iat)
    except Exception:
        return None
