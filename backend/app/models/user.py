from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4
from sqlmodel import Field, SQLModel, Index


class User(SQLModel, table=True):
    """User model for authentication and user management."""
    
    __tablename__ = "users"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True, nullable=False)
    phone: Optional[str] = Field(default=None, nullable=True, index=True, max_length=20)
    email: Optional[str] = Field(default=None, nullable=True, index=True, max_length=255)
    is_active: bool = Field(default=True, nullable=False)
    role: str = Field(default="free", nullable=False, max_length=50)  # free, vip, admin
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    
    __table_args__ = (
        Index("ix_users_phone", "phone", unique=True, postgresql_where="phone IS NOT NULL"),
        Index("ix_users_email", "email", unique=True, postgresql_where="email IS NOT NULL"),
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "phone": "13800138000",
                "email": None,
                "is_active": True,
                "role": "free",
                "created_at": "2025-01-01T00:00:00",
                "updated_at": "2025-01-01T00:00:00",
            }
        }



