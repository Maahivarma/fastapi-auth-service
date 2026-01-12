"""
Authentication dependencies for FastAPI routes
"""
from typing import Optional
from fastapi import Depends, HTTPException, status, Security
from fastapi.security import OAuth2PasswordBearer, HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.database.base import get_db
from app.models.user import User
from app.core.security import verify_access_token
from app.core.auth_logger import log_token_validation, log_authorization_failure
from app.services.user_service import UserService

# OAuth2 scheme for form-based token extraction (OAuth2 compatible)
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="api/v1/auth/login/oauth",
    scheme_name="OAuth2PasswordBearer"
)

# HTTP Bearer scheme for Authorization header token extraction
http_bearer_scheme = HTTPBearer(
    scheme_name="HTTPBearer",
    auto_error=False  # Don't auto-raise error, we'll handle it manually
)


def extract_token_from_header(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(http_bearer_scheme)
) -> str:
    """
    Extract JWT token from Authorization header.
    Supports Bearer token format: "Authorization: Bearer <token>"
    
    Args:
        credentials: HTTP Bearer credentials from Authorization header
        
    Returns:
        JWT token string
        
    Raises:
        HTTPException: If no token is provided
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated. Please provide a valid token in the Authorization header.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return credentials.credentials


async def get_current_user(
    token: str = Depends(extract_token_from_header),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency that extracts and validates JWT tokens from Authorization header.
    Returns the current authenticated user.
    
    This dependency:
    1. Extracts the JWT token from the Authorization header (Bearer token)
    2. Validates the token signature and expiration
    3. Extracts user ID from token payload
    4. Fetches user from database
    5. Returns the authenticated User object
    
    Usage:
        @router.get("/protected")
        async def protected_route(current_user: User = Depends(get_current_user)):
            return {"user_id": current_user.id}
    
    Args:
        token: JWT access token extracted from Authorization header
        db: Database session
        
    Returns:
        Authenticated User object
        
    Raises:
        HTTPException: 
            - 401 if token is missing, invalid, expired, or user not found
            - 403 if user account is inactive
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # Verify access token (signature, expiration, type)
    # First verify without version check to get user_id
    is_valid, payload, error_message = verify_access_token(token)
    if not is_valid or payload is None:
        log_token_validation(
            success=False,
            error=error_message or "Invalid or expired token",
            token_type="access"
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error_message or "Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Extract user ID from token payload (subject claim)
    user_id: Optional[int] = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token: missing user identifier",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Fetch user from database
    user = UserService.get_user(db, user_id=user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Verify token version matches user's current token version
    token_version_in_payload = payload.get("token_version")
    if token_version_in_payload is not None and user.token_version != token_version_in_payload:
        log_token_validation(
            user_id=user.id,
            success=False,
            error="Token version mismatch - token invalidated",
            token_type="access"
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has been invalidated. Please login again.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Log successful token validation (debug level)
    log_token_validation(
        user_id=user.id,
        success=True,
        token_type="access"
    )

    # Check if user account is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency that ensures the current user is active.
    This is already checked in get_current_user, but provided for explicit use.
    
    Args:
        current_user: Current authenticated user from get_current_user
        
    Returns:
        Active User object
        
    Raises:
        HTTPException: 403 if user is inactive
    """
    # Note: get_current_user already checks is_active, but we keep this
    # for explicit dependency chains and clarity
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    return current_user


async def get_current_manager(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency that requires MANAGER role.
    Blocks unauthorized users with 403 Forbidden error.
    
    Usage:
        @router.get("/manager-only")
        async def manager_endpoint(current_user: User = Depends(get_current_manager)):
            return {"message": "Manager access granted"}
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        User object with MANAGER role
        
    Raises:
        HTTPException: 403 if user does not have MANAGER role
    """
    from app.models.role import RoleEnum
    if current_user.role != RoleEnum.MANAGER:
        log_authorization_failure(
            user_id=current_user.id,
            email=current_user.email,
            required_role="MANAGER",
            user_role=current_user.role
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Manager role required.",
            headers={"X-Required-Role": "MANAGER"}
        )
    return current_user


async def get_current_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency that requires ADMIN role.
    Blocks unauthorized users with 403 Forbidden error.
    
    Usage:
        @router.get("/admin-only")
        async def admin_endpoint(current_user: User = Depends(get_current_admin)):
            return {"message": "Admin access granted"}
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        User object with ADMIN role
        
    Raises:
        HTTPException: 403 if user does not have ADMIN role
    """
    from app.models.role import RoleEnum
    if current_user.role != RoleEnum.ADMIN:
        log_authorization_failure(
            user_id=current_user.id,
            email=current_user.email,
            required_role="ADMIN",
            user_role=current_user.role
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Admin role required.",
            headers={"X-Required-Role": "ADMIN"}
        )
    return current_user


async def get_current_admin_or_manager(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency that requires ADMIN or MANAGER role.
    Blocks unauthorized users with 403 Forbidden error.
    
    Usage:
        @router.get("/admin-or-manager")
        async def admin_manager_endpoint(
            current_user: User = Depends(get_current_admin_or_manager)
        ):
            return {"message": "Admin or Manager access granted"}
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        User object with ADMIN or MANAGER role
        
    Raises:
        HTTPException: 403 if user does not have ADMIN or MANAGER role
    """
    from app.models.role import RoleEnum
    if current_user.role not in [RoleEnum.ADMIN, RoleEnum.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Admin or Manager role required.",
            headers={"X-Required-Role": "ADMIN, MANAGER"}
        )
    return current_user


async def get_current_superuser(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency that requires ADMIN role (alias for get_current_admin).
    Provided for backward compatibility.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        User object with ADMIN role
        
    Raises:
        HTTPException: 403 if user does not have ADMIN role
    """
    from app.models.role import RoleEnum
    if current_user.role != RoleEnum.ADMIN:
        log_authorization_failure(
            user_id=current_user.id,
            email=current_user.email,
            required_role="ADMIN",
            user_role=current_user.role
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Admin role required.",
            headers={"X-Required-Role": "ADMIN"}
        )
    return current_user
