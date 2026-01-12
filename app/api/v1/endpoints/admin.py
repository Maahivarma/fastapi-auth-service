"""
Admin-only protected endpoints
"""
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status, Security
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session

from app.database.base import get_db
from app.models.user import User
from app.schemas.user import User as UserSchema
from app.services.user_service import UserService
from app.auth.dependencies import get_current_admin

router = APIRouter()

# Security scheme for Swagger
security = HTTPBearer()


@router.get(
    "/dashboard",
    response_model=Dict[str, Any],
    dependencies=[Depends(security)],
    summary="Admin dashboard",
    description="""
    Get admin dashboard with system statistics.
    
    **Authentication:** Required (Bearer token)
    **Authorization:** ADMIN role required
    
    **Returns:**
    - Admin user information
    - System statistics (total users, active users, inactive users)
    
    **Use cases:**
    - View system overview
    - Monitor user activity
    - Access admin-only metrics
    """,
    response_description="Admin dashboard data",
    tags=["admin"]
)
async def admin_dashboard(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Admin dashboard with system statistics.
    
    **Example Response:**
    ```json
    {
        "message": "Welcome to Admin Dashboard",
        "admin": {
            "id": 1,
            "email": "admin@example.com",
            "role": "ADMIN"
        },
        "statistics": {
            "total_users": 100,
            "active_users": 95,
            "inactive_users": 5
        }
    }
    ```
    """
    # Get system statistics
    total_users = len(UserService.get_users(db, skip=0, limit=10000))
    active_users = len([u for u in UserService.get_users(db, skip=0, limit=10000) if u.is_active])
    
    return {
        "message": "Welcome to Admin Dashboard",
        "admin": {
            "id": current_user.id,
            "email": current_user.email,
            "role": current_user.role
        },
        "statistics": {
            "total_users": total_users,
            "active_users": active_users,
            "inactive_users": total_users - active_users
        }
    }


@router.get(
    "/users/all",
    response_model=List[UserSchema],
    dependencies=[Depends(security)],
    summary="Get all users (Admin)",
    description="""
    Get all users including inactive accounts.
    
    **Authentication:** Required (Bearer token)
    **Authorization:** ADMIN role required
    
    **Differences from regular user list:**
    - Includes inactive users
    - Shows all user details
    - No access restrictions
    
    **Pagination:**
    - `skip`: Number of records to skip (default: 0)
    - `limit`: Maximum number of records (default: 100)
    """,
    response_description="List of all users",
    tags=["admin"]
)
async def get_all_users_admin(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Get all users including inactive accounts (Admin only).
    """
    users = UserService.get_users(db, skip=skip, limit=limit)
    return [UserSchema.model_validate(user) for user in users]


@router.post(
    "/users/{user_id}/activate",
    response_model=UserSchema,
    dependencies=[Depends(security)],
    summary="Activate user account",
    description="""
    Activate a user account.
    
    **Authentication:** Required (Bearer token)
    **Authorization:** ADMIN role required
    
    **Use cases:**
    - Reactivate suspended accounts
    - Enable new user accounts
    - Restore access for users
    """,
    response_description="Activated user details",
    tags=["admin"]
)
async def activate_user(
    user_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Activate a user account (Admin only).
    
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
    from app.schemas.user import UserUpdate
    user_update = UserUpdate(is_active=True)
    updated_user = UserService.update_user(db, user_id=user_id, user_update=user_update)
    
    if updated_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserSchema.model_validate(updated_user)


@router.post(
    "/users/{user_id}/deactivate",
    response_model=UserSchema,
    dependencies=[Depends(security)],
    summary="Deactivate user account",
    description="""
    Deactivate a user account.
    
    **Authentication:** Required (Bearer token)
    **Authorization:** ADMIN role required
    
    **Effects:**
    - User cannot login
    - All tokens become invalid
    - User data is preserved
    
    **Use cases:**
    - Suspend user accounts
    - Temporarily disable access
    - Security measures
    """,
    response_description="Deactivated user details",
    tags=["admin"]
)
async def deactivate_user(
    user_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Deactivate a user account (Admin only).
    
    **Warning:** Deactivated users cannot login until reactivated.
    """
    from app.schemas.user import UserUpdate
    user_update = UserUpdate(is_active=False)
    updated_user = UserService.update_user(db, user_id=user_id, user_update=user_update)
    
    if updated_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserSchema.model_validate(updated_user)


@router.get(
    "/system/info",
    response_model=Dict[str, Any],
    dependencies=[Depends(security)],
    summary="Get system information",
    description="""
    Get system information and statistics.
    
    **Authentication:** Required (Bearer token)
    **Authorization:** ADMIN role required
    
    **Returns:**
    - System configuration
    - User statistics by role
    - Total user count
    
    **Use cases:**
    - System monitoring
    - User analytics
    - Configuration verification
    """,
    response_description="System information",
    tags=["admin"]
)
async def get_system_info(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Get system information (Admin only).
    
    **Example Response:**
    ```json
    {
        "system": {
            "project_name": "FastAPI Auth Service",
            "version": "0.1.0",
            "api_version": "/api/v1"
        },
        "users_by_role": {
            "USER": 80,
            "MANAGER": 15,
            "ADMIN": 5
        },
        "total_users": 100
    }
    ```
    """
    from app.core.config import settings
    
    all_users = UserService.get_users(db, skip=0, limit=10000)
    users_by_role = {}
    for user in all_users:
        role = user.role
        users_by_role[role] = users_by_role.get(role, 0) + 1
    
    return {
        "system": {
            "project_name": settings.PROJECT_NAME,
            "version": settings.VERSION,
            "api_version": settings.API_V1_STR
        },
        "users_by_role": users_by_role,
        "total_users": len(all_users)
    }
