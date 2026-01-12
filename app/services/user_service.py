"""
User service for business logic
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import (
    get_password_hash,
    verify_password,
    needs_rehash,
    rehash_password
)


class UserService:
    """User service class"""

    @staticmethod
    def get_user(db: Session, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """Get user by email"""
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
        """Get all users with pagination"""
        return db.query(User).offset(skip).limit(limit).all()

    @staticmethod
    def get_users_by_role(db: Session, role: str, skip: int = 0, limit: int = 100) -> List[User]:
        """Get users by role"""
        return db.query(User).filter(User.role == role.upper()).offset(skip).limit(limit).all()

    @staticmethod
    def create_user(db: Session, user: UserCreate) -> User:
        """Create a new user"""
        hashed_password = get_password_hash(user.password)
        db_user = User(
            email=user.email,
            hashed_password=hashed_password,
            role=user.role,
            is_active=user.is_active,
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def update_user(db: Session, user_id: int, user_update: UserUpdate) -> Optional[User]:
        """Update a user"""
        db_user = db.query(User).filter(User.id == user_id).first()
        if not db_user:
            return None

        update_data = user_update.model_dump(exclude_unset=True)
        if "password" in update_data:
            update_data["hashed_password"] = get_password_hash(update_data.pop("password"))

        for field, value in update_data.items():
            setattr(db_user, field, value)

        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def delete_user(db: Session, user_id: int) -> bool:
        """Delete a user"""
        db_user = db.query(User).filter(User.id == user_id).first()
        if not db_user:
            return False

        db.delete(db_user)
        db.commit()
        return True

    @staticmethod
    def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
        """
        Authenticate a user and rehash password if needed.
        
        Args:
            db: Database session
            email: User email
            password: Plain text password
            
        Returns:
            User object if authentication successful, None otherwise
        """
        user = UserService.get_user_by_email(db, email)
        if not user:
            return None
        
        if not verify_password(password, user.hashed_password):
            return None
        
        # Rehash password if the hash is outdated (e.g., bcrypt rounds changed)
        new_hash = rehash_password(password, user.hashed_password)
        if new_hash:
            user.hashed_password = new_hash
            db.commit()
            db.refresh(user)
        
        return user

    @staticmethod
    def increment_token_version(db: Session, user_id: int) -> Optional[User]:
        """
        Increment user's token version to invalidate all existing tokens.
        This is used for logout functionality.
        
        Args:
            db: Database session
            user_id: User ID to invalidate tokens for
            
        Returns:
            Updated User object, or None if user not found
        """
        user = UserService.get_user(db, user_id=user_id)
        if not user:
            return None
        
        user.token_version += 1
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def get_token_version(db: Session, user_id: int) -> Optional[int]:
        """
        Get current token version for a user.
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            Token version, or None if user not found
        """
        user = UserService.get_user(db, user_id=user_id)
        if not user:
            return None
        return user.token_version
