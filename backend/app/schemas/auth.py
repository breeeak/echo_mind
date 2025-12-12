from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator
from .user import UserResponse
import re


class SendOTPRequest(BaseModel):
    """Request schema for sending OTP."""
    type: Literal["phone", "email"] = Field(..., description="OTP type: phone or email")
    identifier: str = Field(..., min_length=1, max_length=255, description="Phone number or email address")
    
    @field_validator("identifier")
    @classmethod
    def validate_identifier(cls, value: str, info) -> str:
        """Validate phone number or email format."""
        data = info.data
        if data.get("type") == "phone":
            # Chinese phone number validation
            if not re.match(r"^1[3-9]\d{9}$", value):
                raise ValueError("Invalid phone number format")
        elif data.get("type") == "email":
            # Basic email validation
            if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", value):
                raise ValueError("Invalid email format")
        return value


class SendOTPResponse(BaseModel):
    """Response schema for sending OTP."""
    message: str
    expires_in: int = Field(default=300, description="OTP expiration time in seconds")
    code: Optional[str] = Field(default=None, description="OTP code (only in development mode)")


class VerifyOTPRequest(BaseModel):
    """Request schema for verifying OTP."""
    type: Literal["phone", "email"] = Field(..., description="OTP type: phone or email")
    identifier: str = Field(..., min_length=1, max_length=255, description="Phone number or email address")
    code: str = Field(..., pattern=r"^\d{6}$", description="6-digit OTP code")


class PasswordLoginRequest(BaseModel):
    """Request schema for password login (development/test only)."""
    identifier: str = Field(..., min_length=1, max_length=255, description="Phone number or email address")
    password: str = Field(..., min_length=1, max_length=100, description="Password")


class TokenData(BaseModel):
    """Token data schema."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class QuotaInfo(BaseModel):
    """Quota information schema."""
    total: int = Field(..., description="Total daily quota")
    used: int = Field(..., description="Used quota today")
    remaining: int = Field(..., description="Remaining quota today")


class LoginResponse(BaseModel):
    """Response schema for login (OTP or password)."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse
    quota: QuotaInfo


class RefreshTokenRequest(BaseModel):
    """Request schema for refreshing token."""
    refresh_token: str = Field(..., min_length=1, description="Refresh token")


class RefreshTokenResponse(BaseModel):
    """Response schema for token refresh."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class LogoutRequest(BaseModel):
    """Request schema for logout."""
    refresh_token: Optional[str] = Field(default=None, description="Refresh token to revoke (optional)")
    all_devices: Optional[bool] = Field(default=False, description="Logout from all devices (optional)")


class LogoutResponse(BaseModel):
    """Response schema for logout."""
    message: str = Field(default="登出成功", description="Success message")
