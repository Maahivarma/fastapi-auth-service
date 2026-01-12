"""
Role service for business logic
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.role import Role
from app.models.user import User
from app.schemas.role import RoleCreate, RoleUpdate


class RoleService:
    """Role service class"""

    @staticmethod
    def get_role(db: Session, role_id: int) -> Optional[Role]:
        """Get role by ID"""
        return db.query(Role).filter(Role.id == role_id).first()

    @staticmethod
    def get_role_by_name(db: Session, name: str) -> Optional[Role]:
        """Get role by name"""
        return db.query(Role).filter(Role.name == name).first()

    @staticmethod
    def get_roles(db: Session, skip: int = 0, limit: int = 100) -> List[Role]:
        """Get all roles with pagination"""
        return db.query(Role).offset(skip).limit(limit).all()

    @staticmethod
    def create_role(db: Session, role: RoleCreate) -> Role:
        """Create a new role"""
        db_role = Role(
            name=role.name,
            description=role.description,
        )
        db.add(db_role)
        db.commit()
        db.refresh(db_role)
        return db_role

    @staticmethod
    def update_role(db: Session, role_id: int, role_update: RoleUpdate) -> Optional[Role]:
        """Update a role"""
        db_role = db.query(Role).filter(Role.id == role_id).first()
        if not db_role:
            return None

        update_data = role_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_role, field, value)

        db.commit()
        db.refresh(db_role)
        return db_role

    @staticmethod
    def delete_role(db: Session, role_id: int) -> bool:
        """Delete a role"""
        db_role = db.query(Role).filter(Role.id == role_id).first()
        if not db_role:
            return False

        db.delete(db_role)
        db.commit()
        return True

    @staticmethod
    def assign_role_to_user(db: Session, user_id: int, role_id: int) -> bool:
        """
        Assign a role to a user by updating the user's role field.
        Note: User model uses a string role field, not a relationship.
        """
        user = db.query(User).filter(User.id == user_id).first()
        role = db.query(Role).filter(Role.id == role_id).first()

        if not user or not role:
            return False

        # Update user's role field with the role name
        user.role = role.name.upper()
        db.commit()
        db.refresh(user)
        return True

    @staticmethod
    def remove_role_from_user(db: Session, user_id: int, role_id: int) -> bool:
        """
        Remove a role from a user by setting role back to USER.
        Note: User model uses a string role field, not a relationship.
        """
        user = db.query(User).filter(User.id == user_id).first()
        role = db.query(Role).filter(Role.id == role_id).first()

        if not user or not role:
            return False

        # If user has this role, set it back to USER
        if user.role == role.name.upper():
            from app.models.role import RoleEnum
            user.role = RoleEnum.USER
            db.commit()
            db.refresh(user)
        return True
