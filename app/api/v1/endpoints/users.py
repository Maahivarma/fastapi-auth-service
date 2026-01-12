"""
User management endpoints
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Security
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session

from app.database.base import get_db
from app.schemas.user import User, UserCreate, UserUpdate, UserResponse
from app.services.user_service import UserService
from app.auth.dependencies import get_current_active_user, get_current_superuser
from app.models.user import User as UserModel

router = APIRouter()

# Security scheme for Swagger
security = HTTPBearer()


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(security)],
    summary="Create a new user",
    description="""
    Create a new user account.
    
    **Authorization:** ADMIN role required
    
    **Permissions:**
    - Only administrators can create new users
    - Regular users and managers cannot create users
    
    **Validation:**
    - Email must be unique
    - Password must meet strength requirements
    - Role must be valid (USER, ADMIN, MANAGER)
    """,
    response_description="Created user details",
    tags=["users"]
)
async def create_user(
    user: UserCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_superuser)
):
    """
    Create a new user account (Admin only).
    
    **Authentication:** Required (Bearer token)
    **Authorization:** ADMIN role required
    
    **Example Request:**
    ```json
    {
        "email": "newuser@example.com",
        "password": "SecureP@ssw0rd",
        "role": "USER",
        "is_active": true
    }
    ```
    """
    db_user = UserService.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )
    db_user = UserService.create_user(db=db, user=user)
    return UserResponse.model_validate(db_user)


@router.get(
    "/",
    response_model=List[UserResponse],
    dependencies=[Depends(security)],
    summary="List all users",
    description="""
    Get a paginated list of all users.
    
    **Authentication:** Required (Bearer token)
    **Authorization:** Any authenticated user
    
    **Pagination:**
    - `skip`: Number of records to skip (default: 0)
    - `limit`: Maximum number of records to return (default: 100, max: 1000)
    """,
    response_description="List of users",
    tags=["users"]
)
async def read_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
):
    """
    Get a paginated list of all users.
    
    **Example Response:**
    ```json
    [
        {
            "id": 1,
            "email": "user@example.com",
            "role": "USER",
            "is_active": true,
            "created_at": "2024-01-01T12:00:00"
        }
    ]
    ```
    """
    users = UserService.get_users(db, skip=skip, limit=limit)
    return [UserResponse.model_validate(user) for user in users]


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(security)],
    summary="Get user by ID",
    description="""
    Get details of a specific user by ID.
    
    **Authentication:** Required (Bearer token)
    **Authorization:** Any authenticated user
    
    **Parameters:**
    - `user_id`: User ID (integer)
    """,
    response_description="User details",
    tags=["users"]
)
async def read_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
):
    """
    Get a specific user by ID.
    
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
    db_user = UserService.get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse.model_validate(db_user)


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(security)],
    summary="Update user",
    description="""
    Update user information.
    
    **Authentication:** Required (Bearer token)
    **Authorization:**
    - Users can update their own account
    - ADMIN and MANAGER roles can update any user
    
    **Updateable fields:**
    - email
    - role (ADMIN/MANAGER only)
    - is_active (ADMIN/MANAGER only)
    - password
    """,
    response_description="Updated user details",
    tags=["users"]
)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
):
    """
    Update user information.
    
    **Example Request:**
    ```json
    {
        "email": "updated@example.com",
        "is_active": true
    }
    ```
    """
    # Users can only update themselves unless they're admins/managers
    from app.models.role import RoleEnum
    if user_id != current_user.id and current_user.role not in [RoleEnum.ADMIN, RoleEnum.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )

    db_user = UserService.update_user(db, user_id=user_id, user_update=user_update)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse.model_validate(db_user)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(security)],
    summary="Delete user",
    description="""
    Delete a user account.
    
    **Authentication:** Required (Bearer token)
    **Authorization:** ADMIN role required
    
    **Warning:** This action is permanent and cannot be undone.
    """,
    response_description="No content (204)",
    tags=["users"]
)
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_superuser)
):
    """
    Delete a user account (Admin only).
    
    **Warning:** This permanently deletes the user account.
    """
    success = UserService.delete_user(db, user_id=user_id)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
    return None
