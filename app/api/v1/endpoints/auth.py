"""
Authentication endpoints
"""
from datetime import timedelta, datetime
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database.base import get_db
from app.schemas.auth import (
    Token,
    LoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
    RegisterResponse
)
from app.schemas.user import UserCreate
from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    verify_refresh_token,
    verify_access_token
)
from app.services.user_service import UserService
from app.auth.dependencies import get_current_active_user
from app.models.user import User as UserModel
from app.schemas.user import UserResponse
from app.core.auth_logger import (
    log_registration,
    log_login,
    log_logout,
    log_token_refresh
)
from fastapi import Request

router = APIRouter()


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="""
    Register a new user account.
    
    **Requirements:**
    - Email must be unique and valid
    - Password must be at least 8 characters
    - Password must contain: uppercase, lowercase, digit, and special character
    
    **Roles:**
    - USER (default): Regular user
    - MANAGER: Manager role
    - ADMIN: Administrator role
    
    **Note:** After registration, use the login endpoint to obtain JWT tokens.
    """,
    response_description="User registration details",
    tags=["authentication"]
)
async def register(
    register_data: RegisterRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Register a new user account.
    
    Creates a new user with the provided email, password, and optional role.
    The user account will be created as active by default.
    
    **Example Request:**
    ```json
    {
        "email": "newuser@example.com",
        "password": "SecureP@ssw0rd",
        "role": "USER"
    }
    ```
    """
    # Check if user already exists
    existing_user = UserService.get_user_by_email(db, email=register_data.email)
    if existing_user:
        log_registration(
            email=register_data.email,
            success=False,
            error="Email already registered"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    try:
        # Create user using UserCreate schema (which includes password validation)
        user_create = UserCreate(
            email=register_data.email,
            password=register_data.password,
            role=register_data.role or "USER",
            is_active=True
        )
        
        # Create user in database
        new_user = UserService.create_user(db=db, user=user_create)
        
        # Log successful registration
        log_registration(
            email=new_user.email,
            user_id=new_user.id,
            role=new_user.role,
            success=True
        )
        
        return RegisterResponse(
            id=new_user.id,
            email=new_user.email,
            role=new_user.role,
            is_active=new_user.is_active,
            created_at=new_user.created_at.isoformat() if new_user.created_at else "",
            message="User registered successfully"
        )
    except Exception as e:
        log_registration(
            email=register_data.email,
            success=False,
            error=str(e)
        )
        raise


@router.post(
    "/login",
    response_model=Token,
    summary="User login",
    description="""
    Authenticate user and receive JWT tokens.
    
    **Returns:**
    - `access_token`: JWT token for API authentication (expires in 30 minutes by default)
    - `refresh_token`: JWT token for refreshing access token (expires in 7 days by default)
    - `token_type`: Always "bearer"
    
    **Usage:**
    1. Use the `access_token` in the Authorization header: `Bearer <access_token>`
    2. When access token expires, use `refresh_token` to get a new access token
    3. Store tokens securely (e.g., httpOnly cookies or secure storage)
    
    **Security:**
    - Tokens are invalidated on logout
    - Use HTTPS in production
    - Do not expose tokens in client-side code
    """,
    response_description="JWT access and refresh tokens",
    tags=["authentication"]
)
async def login(
    login_data: LoginRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Authenticate user and return JWT tokens.
    
    **Example Request:**
    ```json
    {
        "email": "user@example.com",
        "password": "SecureP@ssw0rd"
    }
    ```
    
    **Example Response:**
    ```json
    {
        "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        "token_type": "bearer"
    }
    ```
    """
    # Get client IP address for logging
    client_ip = request.client.host if request.client else None
    
    # Validate credentials securely
    user = UserService.authenticate_user(db, login_data.email, login_data.password)
    
    if not user:
        # Log failed login attempt
        log_login(
            email=login_data.email,
            success=False,
            error="Invalid credentials",
            ip_address=client_ip
        )
        # Use generic error message to prevent user enumeration
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        log_login(
            email=login_data.email,
            user_id=user.id,
            success=False,
            error="Account inactive",
            ip_address=client_ip
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive. Please contact administrator."
        )

    # Generate tokens with token version
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.id, "email": user.email, "role": user.role},
        expires_delta=access_token_expires,
        token_version=user.token_version
    )
    refresh_token = create_refresh_token(
        data={"sub": user.id, "email": user.email, "role": user.role},
        token_version=user.token_version
    )

    # Log successful login
    log_login(
        email=user.email,
        user_id=user.id,
        success=True,
        ip_address=client_ip
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


@router.post("/login/oauth", response_model=Token, include_in_schema=False)
async def login_oauth(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    OAuth2 compatible login endpoint (for compatibility with OAuth2 clients).
    Uses form data instead of JSON body.
    
    Note: The 'username' field should contain the email address.
    """
    # Get client IP address for logging
    client_ip = request.client.host if request.client else None
    
    # OAuth2 uses 'username' field, but we use email
    user = UserService.authenticate_user(db, form_data.username, form_data.password)
    
    if not user:
        log_login(
            email=form_data.username,
            success=False,
            error="Invalid credentials",
            ip_address=client_ip
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        log_login(
            email=form_data.username,
            user_id=user.id,
            success=False,
            error="Account inactive",
            ip_address=client_ip
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.id, "email": user.email, "role": user.role},
        expires_delta=access_token_expires,
        token_version=user.token_version
    )
    refresh_token = create_refresh_token(
        data={"sub": user.id, "email": user.email, "role": user.role},
        token_version=user.token_version
    )

    # Log successful login
    log_login(
        email=user.email,
        user_id=user.id,
        success=True,
        ip_address=client_ip
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


@router.post(
    "/refresh",
    response_model=Token,
    summary="Refresh access token",
    description="""
    Refresh access token using a valid refresh token.
    
    **When to use:**
    - When your access token has expired
    - To get a new access token without re-authenticating
    
    **Returns:**
    - New `access_token` and `refresh_token` pair
    - Both tokens are updated with current token version
    
    **Note:** Old tokens become invalid after refresh. Use the new tokens.
    """,
    response_description="New JWT access and refresh tokens",
    tags=["authentication"]
)
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    """
    Refresh access token using a valid refresh token.
    
    **Example Request:**
    ```json
    {
        "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
    }
    ```
    """
    # Verify refresh token
    is_valid, payload, error_message = verify_refresh_token(refresh_data.refresh_token)
    if not is_valid or payload is None:
        log_token_refresh(
            user_id=None,
            email=payload.get("email") if payload else None,
            success=False,
            error=error_message or "Invalid refresh token"
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error_message or "Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Get user from token
    user_id = payload.get("sub")
    user_email = payload.get("email")
    if user_id is None:
        log_token_refresh(
            user_id=None,
            email=user_email,
            success=False,
            error="Invalid token payload"
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Verify user exists and is active
    user = UserService.get_user(db, user_id=user_id)
    if not user:
        log_token_refresh(
            user_id=user_id,
            email=user_email,
            success=False,
            error="User not found"
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        log_token_refresh(
            user_id=user_id,
            email=user.email,
            success=False,
            error="User account inactive"
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    # Verify refresh token version matches user's current token version
    token_version_in_payload = payload.get("token_version")
    if token_version_in_payload is not None and user.token_version != token_version_in_payload:
        log_token_refresh(
            user_id=user_id,
            email=user.email,
            success=False,
            error="Token invalidated"
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has been invalidated. Please login again.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Generate new token pair with current token version
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.id, "email": user.email, "role": user.role},
        expires_delta=access_token_expires,
        token_version=user.token_version
    )
    new_refresh_token = create_refresh_token(
        data={"sub": user.id, "email": user.email, "role": user.role},
        token_version=user.token_version
    )

    # Log successful token refresh
    log_token_refresh(
        user_id=user.id,
        email=user.email,
        success=True
    )

    return {
        "access_token": access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }


@router.post(
    "/logout",
    summary="User logout",
    description="""
    Logout and invalidate all user tokens.
    
    **What happens:**
    1. All existing access and refresh tokens are invalidated
    2. User's token version is incremented
    3. Old tokens cannot be reused
    
    **Security:**
    - Requires valid access token
    - All tokens become invalid immediately
    - User must login again to get new tokens
    
    **Note:** Client should discard stored tokens after logout.
    """,
    response_description="Logout confirmation",
    tags=["authentication"]
)
async def logout(
    current_user: UserModel = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Logout and invalidate all user tokens.
    
    **Security:** Requires authentication (Bearer token in Authorization header)
    
    **Example Response:**
    ```json
    {
        "message": "Successfully logged out. All tokens have been invalidated.",
        "logged_out_at": "2024-01-01T12:00:00"
    }
    ```
    """
    from app.services.user_service import UserService
    
    # Increment token version to invalidate all existing tokens
    updated_user = UserService.increment_token_version(db, current_user.id)
    
    if not updated_user:
        log_logout(
            user_id=current_user.id,
            email=current_user.email,
            success=False,
            error="Failed to increment token version"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to logout. Please try again."
        )
    
    # Log successful logout
    log_logout(
        user_id=current_user.id,
        email=current_user.email,
        success=True
    )
    
    return {
        "message": "Successfully logged out. All tokens have been invalidated.",
        "logged_out_at": datetime.utcnow().isoformat()
    }


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user",
    description="""
    Get current authenticated user information.
    
    **Authentication:** Required (Bearer token)
    
    **Returns:**
    - User ID, email, role, active status, and creation timestamp
    
    **Use cases:**
    - Verify authentication status
    - Get user profile information
    - Check user role and permissions
    """,
    response_description="Current user information",
    tags=["authentication"]
)
async def get_current_user_info(
    current_user: UserModel = Depends(get_current_active_user)
):
    """
    Get current authenticated user information.
    
    **Authentication:** Requires valid JWT access token
    
    **Headers:**
    ```
    Authorization: Bearer <access_token>
    ```
    
    **Example Response:**
    ```json
    {
        "id": 1,
        "email": "user@example.com",
        "role": "USER",
        "is_active": true,
        "created_at": "2024-01-01T12:00:00"
    }
    ```
    """
    return UserResponse.model_validate(current_user)
