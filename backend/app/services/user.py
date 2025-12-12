"""User service for user management operations."""
from typing import Optional
from uuid import UUID
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.models.user import User
from app.schemas.user import UserCreate
from app.core.settings import get_settings

settings = get_settings()


class UserService:
    """Service for user-related operations."""
    
    def get_user_by_id(self, db: Session, user_id: str | UUID) -> Optional[User]:
        """Get user by ID."""
        return db.query(User).filter(User.id == user_id).first()
    
    def get_user_by_phone(self, db: Session, phone: str) -> Optional[User]:
        """Get user by phone number."""
        return db.query(User).filter(User.phone == phone).first()
    
    def get_user_by_email(self, db: Session, email: str) -> Optional[User]:
        """Get user by email address."""
        return db.query(User).filter(User.email == email).first()
    
    def get_user_by_identifier(self, db: Session, identifier: str, type: str) -> Optional[User]:
        """Get user by phone or email based on type."""
        if type == "phone":
            return self.get_user_by_phone(db, identifier)
        elif type == "email":
            return self.get_user_by_email(db, identifier)
        return None
    
    def create_user(self, db: Session, user_data: UserCreate) -> User:
        """Create a new user."""
        user = User(
            phone=user_data.phone,
            email=user_data.email,
            role=user_data.role,
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    
    def get_or_create_user(
        self, 
        db: Session, 
        identifier: str, 
        type: str, 
        role: str = "free"
    ) -> User:
        """Get existing user or create new one."""
        # Check if user exists
        user = self.get_user_by_identifier(db, identifier, type)
        
        if user:
            # Update last login timestamp
            user.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(user)
            return user
        
        # Create new user
        user_data = UserCreate(
            phone=identifier if type == "phone" else None,
            email=identifier if type == "email" else None,
            role=role
        )
        return self.create_user(db, user_data)
    
    def get_or_create_test_user(
        self, 
        db: Session, 
        identifier: str, 
        role: str = "free"
    ) -> User:
        """Get or create test user for development/testing."""
        # Determine type from identifier
        type = "email" if "@" in identifier else "phone"
        
        # Check if test account
        test_account = settings.test_accounts.get(identifier)
        if test_account:
            role = test_account.get("role", role)
        
        return self.get_or_create_user(db, identifier, type, role)
    
    def update_user(self, db: Session, user: User) -> User:
        """Update user information."""
        user.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(user)
        return user



