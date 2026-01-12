"""
Role schemas
"""
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel
from app.models.role import RoleEnum


class RoleBase(BaseModel):
    """Base role schema"""
    name: str
    description: Optional[str] = None


class RoleCreate(RoleBase):
    """Schema for creating a role"""
    pass


class RoleUpdate(BaseModel):
    """Schema for updating a role"""
    name: Optional[str] = None
    description: Optional[str] = None


class Role(RoleBase):
    """Role schema for response"""
    id: int
    created_at: datetime

    model_config = {
        "from_attributes": True
    }


class RoleEnumResponse(BaseModel):
    """Role enum values response"""
    roles: List[str] = [RoleEnum.USER, RoleEnum.ADMIN, RoleEnum.MANAGER]
