"""
Role management endpoints
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.base import get_db
from app.schemas.role import Role, RoleCreate, RoleUpdate, Role as RoleSchema
from app.services.role_service import RoleService
from app.auth.dependencies import get_current_active_user, get_current_superuser
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=Role, status_code=status.HTTP_201_CREATED)
async def create_role(
    role: RoleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_superuser)
):
    """Create a new role (superuser only)"""
    db_role = RoleService.get_role_by_name(db, name=role.name)
    if db_role:
        raise HTTPException(
            status_code=400,
            detail="Role with this name already exists"
        )
    db_role = RoleService.create_role(db=db, role=role)
    return RoleSchema.model_validate(db_role)


@router.get("/", response_model=List[Role])
async def read_roles(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all roles"""
    roles = RoleService.get_roles(db, skip=skip, limit=limit)
    return [RoleSchema.model_validate(role) for role in roles]


@router.get("/{role_id}", response_model=Role)
async def read_role(
    role_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific role"""
    db_role = RoleService.get_role(db, role_id=role_id)
    if db_role is None:
        raise HTTPException(status_code=404, detail="Role not found")
    return RoleSchema.model_validate(db_role)


@router.put("/{role_id}", response_model=Role)
async def update_role(
    role_id: int,
    role_update: RoleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_superuser)
):
    """Update a role (superuser only)"""
    db_role = RoleService.update_role(db, role_id=role_id, role_update=role_update)
    if db_role is None:
        raise HTTPException(status_code=404, detail="Role not found")
    return RoleSchema.model_validate(db_role)


@router.delete("/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_role(
    role_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_superuser)
):
    """Delete a role (superuser only)"""
    success = RoleService.delete_role(db, role_id=role_id)
    if not success:
        raise HTTPException(status_code=404, detail="Role not found")
    return None


@router.post("/{role_id}/assign/{user_id}", status_code=status.HTTP_200_OK)
async def assign_role_to_user(
    role_id: int,
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_superuser)
):
    """Assign a role to a user (superuser only)"""
    success = RoleService.assign_role_to_user(db, user_id=user_id, role_id=role_id)
    if not success:
        raise HTTPException(
            status_code=404,
            detail="User or role not found"
        )
    return {"message": "Role assigned successfully"}


@router.delete("/{role_id}/assign/{user_id}", status_code=status.HTTP_200_OK)
async def remove_role_from_user(
    role_id: int,
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_superuser)
):
    """Remove a role from a user (superuser only)"""
    success = RoleService.remove_role_from_user(db, user_id=user_id, role_id=role_id)
    if not success:
        raise HTTPException(
            status_code=404,
            detail="User or role not found"
        )
    return {"message": "Role removed successfully"}
