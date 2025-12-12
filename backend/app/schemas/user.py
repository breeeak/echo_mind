from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field


class UserBase(BaseModel):
    """Base user schema with common fields."""
    phone: Optional[str] = Field(None, max_length=20, description="User phone number")
    email: Optional[str] = Field(None, max_length=255, description="User email address")
    role: str = Field(default="free", max_length=50, description="User role: free, vip, admin")


class UserCreate(UserBase):
    """Schema for creating a new user."""
    pass


class UserResponse(UserBase):
    """Schema for user response."""
    id: UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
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



