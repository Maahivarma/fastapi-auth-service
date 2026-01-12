"""
Authentication schemas
"""

from typing import Optional
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator


class Token(BaseModel):
    """Token response schema"""

    access_token: str = Field(
        ...,
        description="JWT access token for API authentication",
        example="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
    )
    refresh_token: str = Field(
        ...,
        description="JWT refresh token for obtaining new access tokens",
        example="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
    )
    token_type: str = Field(
        default="bearer",
        description="Token type (always 'bearer' for JWT)",
        example="bearer"
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer"
            }
        }
    }


class TokenData(BaseModel):
    """Token payload data"""

    user_id: Optional[int] = None
    email: Optional[str] = None


class LoginRequest(BaseModel):
    """Login request schema"""

    email: EmailStr = Field(
        ...,
        description="User email address",
        example="user@example.com"
    )
    password: str = Field(
        ...,
        description="User password",
        min_length=8,
        example="SecureP@ssw0rd"
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "email": "user@example.com",
                "password": "SecureP@ssw0rd"
            }
        }
    }


class RegisterRequest(BaseModel):
    """User registration request schema"""

    email: EmailStr = Field(
        ...,
        description="User email address (must be unique)",
        example="newuser@example.com"
    )
    password: str = Field(
        ...,
        description="User password",
        min_length=8,
        example="SecureP@ssw0rd"
    )
    role: Optional[str] = Field(
        default="USER",
        description="User role: USER, ADMIN, or MANAGER",
        example="USER"
    )

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v

        from app.models.role import RoleEnum

        allowed_roles = {role.value for role in RoleEnum}

        role_upper = v.upper()
        if role_upper not in allowed_roles:
            raise ValueError(
                f"Role must be one of: {', '.join(allowed_roles)}"
            )
        return role_upper

    model_config = {
        "json_schema_extra": {
            "example": {
                "email": "newuser@example.com",
                "password": "SecureP@ssw0rd",
                "role": "USER"
            }
        }
    }


class RegisterResponse(BaseModel):
    """User registration response schema"""

    id: int = Field(..., example=1)
    email: EmailStr = Field(..., example="newuser@example.com")
    role: str = Field(..., example="USER")
    is_active: bool = Field(..., example=True)
    created_at: datetime = Field(
        ...,
        example="2024-01-01T12:00:00"
    )
    message: str = Field(
        default="User registered successfully",
        example="User registered successfully"
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": 1,
                "email": "newuser@example.com",
                "role": "USER",
                "is_active": True,
                "created_at": "2024-01-01T12:00:00",
                "message": "User registered successfully"
            }
        }
    }


class RefreshTokenRequest(BaseModel):
    """Refresh token request schema"""

    refresh_token: str = Field(
        ...,
        description="Valid refresh token",
        example="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
    )


class PasswordResetRequest(BaseModel):
    """Password reset request schema"""

    email: EmailStr


class PasswordResetConfirm(BaseModel):
    """Password reset confirmation schema"""

    token: str
    new_password: str = Field(..., min_length=8)
