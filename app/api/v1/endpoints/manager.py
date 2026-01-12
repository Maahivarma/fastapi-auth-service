"""
Manager-only protected endpoints
"""
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.base import get_db
from app.models.user import User
from app.schemas.user import User as UserSchema
from app.services.user_service import UserService
from app.auth.dependencies import get_current_manager

router = APIRouter()


@router.get("/dashboard", response_model=Dict[str, Any])
async def manager_dashboard(
    current_user: User = Depends(get_current_manager),
    db: Session = Depends(get_db)
):
    """
    Manager dashboard endpoint.
    Returns manager-specific information and statistics.
    
    Requires: MANAGER role
    
    Args:
        current_user: Current authenticated manager user
        db: Database session
        
    Returns:
        Dashboard data with manager-specific statistics
    """
    # Get manager-specific statistics
    all_users = UserService.get_users(db, skip=0, limit=10000)
    active_users = [u for u in all_users if u.is_active]
    
    return {
        "message": "Welcome to Manager Dashboard",
        "manager": {
            "id": current_user.id,
            "email": current_user.email,
            "role": current_user.role
        },
        "statistics": {
            "total_users": len(all_users),
            "active_users": len(active_users),
            "inactive_users": len(all_users) - len(active_users)
        },
        "permissions": [
            "View all users",
            "View user statistics",
            "Manage team members"
        ]
    }


@router.get("/users/active", response_model=List[UserSchema])
async def get_active_users(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_manager),
    db: Session = Depends(get_db)
):
    """
    Get all active users (manager-only endpoint).
    Managers can view active users but not inactive ones.
    
    Requires: MANAGER role
    
    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        current_user: Current authenticated manager user
        db: Database session
        
    Returns:
        List of active users only
    """
    all_users = UserService.get_users(db, skip=skip, limit=limit)
    active_users = [user for user in all_users if user.is_active]
    return [UserSchema.model_validate(user) for user in active_users]


@router.get("/users/statistics", response_model=Dict[str, Any])
async def get_user_statistics(
    current_user: User = Depends(get_current_manager),
    db: Session = Depends(get_db)
):
    """
    Get user statistics (manager-only endpoint).
    
    Requires: MANAGER role
    
    Args:
        current_user: Current authenticated manager user
        db: Database session
        
    Returns:
        User statistics
    """
    all_users = UserService.get_users(db, skip=0, limit=10000)
    
    stats = {
        "total_users": len(all_users),
        "active_users": len([u for u in all_users if u.is_active]),
        "inactive_users": len([u for u in all_users if not u.is_active]),
        "users_by_role": {}
    }
    
    from app.models.role import RoleEnum
    for role in RoleEnum.get_all():
        stats["users_by_role"][role] = len([u for u in all_users if u.role == role])
    
    return stats


@router.get("/team/members", response_model=List[UserSchema])
async def get_team_members(
    current_user: User = Depends(get_current_manager),
    db: Session = Depends(get_db)
):
    """
    Get team members (manager-only endpoint).
    Returns users with USER role (team members).
    
    Requires: MANAGER role
    
    Args:
        current_user: Current authenticated manager user
        db: Database session
        
    Returns:
        List of team members (USER role)
    """
    from app.models.role import RoleEnum
    all_users = UserService.get_users(db, skip=0, limit=10000)
    team_members = [
        user for user in all_users 
        if user.role == RoleEnum.USER and user.is_active
    ]
    return [UserSchema.model_validate(user) for user in team_members]


@router.get("/permissions", response_model=Dict[str, Any])
async def get_manager_permissions(
    current_user: User = Depends(get_current_manager)
):
    """
    Get manager permissions and capabilities.
    
    Requires: MANAGER role
    
    Args:
        current_user: Current authenticated manager user
        
    Returns:
        Manager permissions and capabilities
    """
    return {
        "role": current_user.role,
        "permissions": [
            "view_all_active_users",
            "view_user_statistics",
            "view_team_members",
            "view_manager_dashboard"
        ],
        "restrictions": [
            "cannot_view_inactive_users",
            "cannot_activate_deactivate_users",
            "cannot_delete_users",
            "cannot_modify_user_roles"
        ]
    }
