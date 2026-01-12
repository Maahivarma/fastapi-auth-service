"""
User schemas
"""
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, field_validator
from app.models.role import RoleEnum


class UserBase(BaseModel):
    """Base user schema"""
    email: EmailStr
    role: str = Field(default="USER", description="User role: USER, ADMIN, or MANAGER")
    is_active: bool = True

    @field_validator("role")
    @classmethod
    def validate_role(cls, v):
        """Validate role value"""
        valid_roles = [RoleEnum.USER, RoleEnum.ADMIN, RoleEnum.MANAGER]
        if v.upper() not in valid_roles:
            raise ValueError(f"Role must be one of: {', '.join(valid_roles)}")
        return v.upper()


class UserCreate(UserBase):
    """Schema for creating a user"""
    password: str = Field(..., min_length=8, max_length=128, description="User password (minimum 8 characters)")

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v):
        """Validate password strength"""
        from app.core.security import check_password_strength
        is_valid, message = check_password_strength(v)
        if not is_valid:
            raise ValueError(message)
        return v


class UserUpdate(BaseModel):
    """Schema for updating a user"""
    email: Optional[EmailStr] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None
    password: Optional[str] = Field(None, min_length=8, max_length=128)

    @field_validator("role")
    @classmethod
    def validate_role(cls, v):
        """Validate role value"""
        if v is not None:
            valid_roles = [RoleEnum.USER, RoleEnum.ADMIN, RoleEnum.MANAGER]
            if v.upper() not in valid_roles:
                raise ValueError(f"Role must be one of: {', '.join(valid_roles)}")
            return v.upper()
        return v

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v):
        """Validate password strength if provided"""
        if v is not None:
            from app.core.security import check_password_strength
            is_valid, message = check_password_strength(v)
            if not is_valid:
                raise ValueError(message)
        return v


class UserInDB(UserBase):
    """User schema in database"""
    id: int
    hashed_password: str
    created_at: datetime

    model_config = {
        "from_attributes": True
    }


class User(UserBase):
    """User schema for response"""
    id: int = Field(..., description="User ID", example=1)
    created_at: datetime = Field(..., description="Account creation timestamp", example="2024-01-01T12:00:00")

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "example": {
                "id": 1,
                "email": "user@example.com",
                "role": "USER",
                "is_active": True,
                "created_at": "2024-01-01T12:00:00"
            }
        }
    }


class UserResponse(User):
    """User response schema with all fields"""
    pass
