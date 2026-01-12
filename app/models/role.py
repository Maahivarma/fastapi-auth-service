"""
Role model and enum values
"""
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.database.base import Base


class Role(Base):
    """Role model (optional - for reference/management)"""
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# Role enum values
class RoleEnum:
    """Role enum values - USER, ADMIN, MANAGER"""
    USER = "USER"
    ADMIN = "ADMIN"
    MANAGER = "MANAGER"
    
    @classmethod
    def get_all(cls):
        """Get all role values"""
        return [cls.USER, cls.ADMIN, cls.MANAGER]
    
    @classmethod
    def is_valid(cls, role: str) -> bool:
        """Check if role is valid"""
        return role.upper() in cls.get_all()
