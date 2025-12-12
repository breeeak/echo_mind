"""Authentication API routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from redis import Redis
from app.api.v1.deps import get_db, get_redis, get_current_user
from app.schemas.auth import (
    SendOTPRequest,
    SendOTPResponse,
    VerifyOTPRequest,
    PasswordLoginRequest,
    LoginResponse,
    RefreshTokenRequest,
    RefreshTokenResponse,
    LogoutRequest,
    LogoutResponse,
    QuotaInfo,
)
from app.schemas.user import UserResponse
from app.services.otp import OTPService
from app.services.jwt import JWTService
from app.services.user import UserService
from app.services.quota import QuotaService
from app.core.settings import get_settings
from app.middleware.request_context import g

settings = get_settings()
router = APIRouter(prefix="/auth", tags=["auth"])
security = HTTPBearer()


@router.post("/send-otp", response_model=dict)
async def send_otp(
    request: SendOTPRequest,
    redis: Redis = Depends(get_redis)
):
    """Send OTP code to phone or email.
    
    Rate limits:
    - 1 request per minute
    - 10 requests per day
    """
    otp_service = OTPService(redis)
    
    try:
        result = await otp_service.send_otp(request.identifier, request.type)
        
        response_data = SendOTPResponse(
            message=result["message"],
            expires_in=result["expires_in"],
            code=result.get("code")  # Only included in debug mode
        )
        
        return {
            "data": response_data.model_dump(exclude_none=True),
            "requestId": g.request_id
        }
    except Exception as e:
        error_msg = str(e)
        if "RATE_LIMIT_EXCEEDED" in error_msg:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail={
                    "code": "RATE_LIMIT_EXCEEDED",
                    "message": error_msg.replace("RATE_LIMIT_EXCEEDED: ", "")
                }
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": "OTP_SEND_FAILED",
                "message": "发送验证码失败，请稍后重试"
            }
        )


@router.post("/verify-otp", response_model=dict)
async def verify_otp(
    request: VerifyOTPRequest,
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis)
):
    """Verify OTP code and login/register user."""
    otp_service = OTPService(redis)
    jwt_service = JWTService()
    user_service = UserService()
    quota_service = QuotaService(redis)
    
    # Verify OTP
    verify_result = otp_service.verify_otp(request.identifier, request.type, request.code)
    
    if not verify_result["valid"]:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "code": "INVALID_OTP",
                "message": verify_result.get("reason", "验证码无效")
            }
        )
    
    # Get or create user
    user = user_service.get_or_create_user(db, request.identifier, request.type)
    
    # Initialize quota for new users
    quota = quota_service.init_quota(str(user.id), user.role)
    
    # Generate tokens
    tokens = jwt_service.create_tokens(user)
    
    # Build response
    response_data = LoginResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        token_type="bearer",
        user=UserResponse.model_validate(user),
        quota=QuotaInfo(**quota)
    )
    
    return {
        "data": response_data.model_dump(),
        "requestId": g.request_id
    }


@router.post("/password/login", response_model=dict)
async def password_login(
    request: PasswordLoginRequest,
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis)
):
    """Password login for development/testing only.
    
    Test accounts:
    - 13800138000 / test123 - Free user
    - vip@echomind.com / vip123 - VIP user
    - admin@echomind.com / admin123 - Admin user
    """
    # Check if password login is enabled
    if not settings.debug and settings.auth_mode == "otp":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "code": "PASSWORD_LOGIN_DISABLED",
                "message": "密码登录已禁用"
            }
        )
    
    # Check test accounts
    test_account = settings.test_accounts.get(request.identifier)
    if not test_account:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "code": "INVALID_CREDENTIALS",
                "message": "账号或密码错误"
            }
        )
    
    # Verify password
    if test_account["password"] != request.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "code": "INVALID_CREDENTIALS",
                "message": "账号或密码错误"
            }
        )
    
    # Get or create user
    user_service = UserService()
    user = user_service.get_or_create_test_user(
        db, 
        request.identifier, 
        role=test_account["role"]
    )
    
    # Initialize quota
    quota_service = QuotaService(redis)
    quota = quota_service.init_quota(str(user.id), user.role)
    
    # Generate tokens
    jwt_service = JWTService()
    tokens = jwt_service.create_tokens(user)
    
    # Build response
    response_data = LoginResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        token_type="bearer",
        user=UserResponse.model_validate(user),
        quota=QuotaInfo(**quota)
    )
    
    return {
        "data": response_data.model_dump(),
        "requestId": g.request_id
    }


@router.post("/refresh", response_model=dict)
async def refresh_token(
    request: RefreshTokenRequest,
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis)
):
    """Refresh access token using refresh token with rotation and blacklist checking."""
    jwt_service = JWTService()
    
    try:
        # Use enhanced refresh_tokens method with rotation and blacklist
        result = await jwt_service.refresh_tokens(
            request.refresh_token,
            redis,
            db
        )
        
        response_data = RefreshTokenResponse(
            access_token=result["accessToken"],
            refresh_token=result["refreshToken"],
            token_type="bearer"
        )
        
        return {
            "data": response_data.model_dump(),
            "requestId": g.request_id
        }
    except HTTPException:
        # Re-raise HTTPException from service layer
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": "TOKEN_REFRESH_FAILED",
                "message": "刷新令牌失败，请重新登录"
            }
        )


@router.get("/me", response_model=dict)
async def get_current_user_info(
    current_user = Depends(get_current_user),
    redis: Redis = Depends(get_redis)
):
    """Get current authenticated user information."""
    # Get quota info
    quota_service = QuotaService(redis)
    quota = quota_service.get_quota(str(current_user.id), current_user.role)
    
    return {
        "data": {
            "user": UserResponse.model_validate(current_user).model_dump(),
            "quota": QuotaInfo(**quota).model_dump()
        },
        "requestId": g.request_id
    }


@router.post("/logout", response_model=dict)
async def logout(
    request: LogoutRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    redis: Redis = Depends(get_redis)
):
    """Logout user by revoking access and refresh tokens.
    
    The access token must be provided in the Authorization header.
    Optionally, the refresh token can be sent in the request body to revoke it as well.
    
    Both tokens will be added to the blacklist to prevent further use.
    """
    jwt_service = JWTService()
    
    try:
        # Extract and revoke access token from Authorization header
        access_token = credentials.credentials
        access_payload = jwt_service.verify_token(access_token)
        if access_payload:
            access_jti = access_payload.get("jti")
            access_exp = access_payload.get("exp")
            if access_jti and access_exp:
                await jwt_service.revoke_token(access_jti, access_exp, redis, reason="logout")
        
        # Revoke refresh token if provided
        if request.refresh_token:
            try:
                refresh_payload = jwt_service.verify_token(request.refresh_token)
                if refresh_payload:
                    refresh_jti = refresh_payload.get("jti")
                    refresh_exp = refresh_payload.get("exp")
                    if refresh_jti and refresh_exp:
                        await jwt_service.revoke_token(refresh_jti, refresh_exp, redis, reason="logout")
            except Exception:
                # If refresh token is invalid, we still continue with logout
                # Client should clear local state regardless
                pass
        
        response_data = LogoutResponse(message="登出成功")
        
        return {
            "data": response_data.model_dump(),
            "requestId": g.request_id
        }
    except Exception as e:
        # Even if backend logout fails, we should return success
        # so the client clears local state
        response_data = LogoutResponse(message="登出成功")
        return {
            "data": response_data.model_dump(),
            "requestId": g.request_id
        }

