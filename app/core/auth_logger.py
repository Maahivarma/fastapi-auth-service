"""
Authentication event logging utilities
"""
import logging
from typing import Optional
from datetime import datetime

auth_logger = logging.getLogger("app.auth")


def log_registration(
    email: str,
    user_id: Optional[int] = None,
    role: Optional[str] = None,
    success: bool = True,
    error: Optional[str] = None
) -> None:
    """
    Log user registration event.
    
    Args:
        email: User email
        user_id: User ID if registration successful
        role: User role
        success: Whether registration was successful
        error: Error message if registration failed
    """
    if success:
        auth_logger.info(
            f"User registration successful - email: {email}, user_id: {user_id}, role: {role}"
        )
    else:
        auth_logger.warning(
            f"User registration failed - email: {email}, error: {error}"
        )


def log_login(
    email: str,
    user_id: Optional[int] = None,
    success: bool = True,
    error: Optional[str] = None,
    ip_address: Optional[str] = None
) -> None:
    """
    Log user login event.
    
    Args:
        email: User email
        user_id: User ID if login successful
        success: Whether login was successful
        error: Error message if login failed
        ip_address: Client IP address
    """
    if success:
        auth_logger.info(
            f"User login successful - email: {email}, user_id: {user_id}, ip: {ip_address or 'unknown'}"
        )
    else:
        auth_logger.warning(
            f"User login failed - email: {email}, error: {error}, ip: {ip_address or 'unknown'}"
        )


def log_logout(
    user_id: int,
    email: str,
    success: bool = True,
    error: Optional[str] = None
) -> None:
    """
    Log user logout event.
    
    Args:
        user_id: User ID
        email: User email
        success: Whether logout was successful
        error: Error message if logout failed
    """
    if success:
        auth_logger.info(
            f"User logout successful - user_id: {user_id}, email: {email}"
        )
    else:
        auth_logger.error(
            f"User logout failed - user_id: {user_id}, email: {email}, error: {error}"
        )


def log_token_refresh(
    user_id: int,
    email: str,
    success: bool = True,
    error: Optional[str] = None
) -> None:
    """
    Log token refresh event.
    
    Args:
        user_id: User ID
        email: User email
        success: Whether token refresh was successful
        error: Error message if refresh failed
    """
    if success:
        auth_logger.info(
            f"Token refresh successful - user_id: {user_id}, email: {email}"
        )
    else:
        auth_logger.warning(
            f"Token refresh failed - user_id: {user_id}, email: {email}, error: {error}"
        )


def log_token_validation(
    user_id: Optional[int] = None,
    success: bool = True,
    error: Optional[str] = None,
    token_type: Optional[str] = None
) -> None:
    """
    Log token validation event.
    
    Args:
        user_id: User ID if validation successful
        success: Whether token validation was successful
        error: Error message if validation failed
        token_type: Type of token (access/refresh)
    """
    if success:
        auth_logger.debug(
            f"Token validation successful - user_id: {user_id}, type: {token_type}"
        )
    else:
        auth_logger.warning(
            f"Token validation failed - error: {error}, type: {token_type}"
        )


def log_authorization_failure(
    user_id: int,
    email: str,
    required_role: str,
    user_role: str,
    endpoint: Optional[str] = None
) -> None:
    """
    Log authorization failure event.
    
    Args:
        user_id: User ID
        email: User email
        required_role: Required role for the endpoint
        user_role: User's actual role
        endpoint: Endpoint that was accessed
    """
    auth_logger.warning(
        f"Authorization failure - user_id: {user_id}, email: {email}, "
        f"required_role: {required_role}, user_role: {user_role}, endpoint: {endpoint or 'unknown'}"
    )


def log_password_change(
    user_id: int,
    email: str,
    success: bool = True,
    error: Optional[str] = None
) -> None:
    """
    Log password change event.
    
    Args:
        user_id: User ID
        email: User email
        success: Whether password change was successful
        error: Error message if change failed
    """
    if success:
        auth_logger.info(
            f"Password change successful - user_id: {user_id}, email: {email}"
        )
    else:
        auth_logger.error(
            f"Password change failed - user_id: {user_id}, email: {email}, error: {error}"
        )
