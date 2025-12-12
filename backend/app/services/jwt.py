"""JWT token generation and verification service."""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from uuid import uuid4
import json
import time
from jose import JWTError, jwt
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from redis import Redis
from app.core.settings import get_settings
from app.models.user import User

settings = get_settings()


class JWTService:
    """Service for JWT token operations."""
    
    def __init__(self):
        self.secret_key = settings.jwt_secret_key
        self.algorithm = settings.jwt_algorithm
        self.access_token_expire_minutes = settings.jwt_access_token_expire_minutes
        self.refresh_token_expire_days = settings.jwt_refresh_token_expire_days
    
    def create_access_token(self, user: User) -> str:
        """Create a new access token for a user."""
        now = datetime.utcnow()
        expires_delta = timedelta(minutes=self.access_token_expire_minutes)
        expire = now + expires_delta
        
        payload = {
            "sub": str(user.id),
            "jti": str(uuid4()),
            "role": user.role,
            "scope": ["read", "write"],
            "exp": expire,
            "iat": now,
            "type": "access"
        }
        
        encoded_jwt = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def create_refresh_token(self, user: User) -> str:
        """Create a new refresh token for a user."""
        now = datetime.utcnow()
        expires_delta = timedelta(days=self.refresh_token_expire_days)
        expire = now + expires_delta
        
        payload = {
            "sub": str(user.id),
            "jti": str(uuid4()),
            "exp": expire,
            "iat": now,
            "type": "refresh"
        }
        
        encoded_jwt = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def create_tokens(self, user: User) -> Dict[str, str]:
        """Create both access and refresh tokens for a user."""
        return {
            "access_token": self.create_access_token(user),
            "refresh_token": self.create_refresh_token(user)
        }
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verify a JWT token and return its payload."""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError:
            return None
    
    def refresh_access_token(self, user: User) -> str:
        """Create a new access token for token refresh.
        
        Note: This method now requires a User object to ensure we refresh
        with current user data from the database.
        """
        return self.create_access_token(user)
    
    async def refresh_tokens(
        self, 
        refresh_token: str,
        redis: Redis,
        db: Session
    ) -> Dict[str, Any]:
        """
        刷新 access token（带 Refresh Token Rotation）
        
        Args:
            refresh_token: Current refresh token
            redis: Redis client for blacklist checking
            db: Database session for user validation
        
        Returns:
            {
                "accessToken": str,
                "refreshToken": str,  # New refresh token (rotation)
                "expiresIn": int      # Access token expiry in seconds
            }
        
        Raises:
            HTTPException(401): Token invalid/expired/blacklisted or user inactive
        """
        # 1. Verify refresh token signature and expiration
        try:
            payload = jwt.decode(refresh_token, self.secret_key, algorithms=[self.algorithm])
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "code": "INVALID_REFRESH_TOKEN",
                    "message": "Invalid or expired refresh token"
                }
            )
        
        jti = payload.get("jti")
        user_id = payload.get("sub")
        token_type = payload.get("type")
        
        # Verify token type
        if token_type != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "code": "INVALID_TOKEN_TYPE",
                    "message": "Token is not a refresh token"
                }
            )
        
        # 2. Check blacklist
        blacklist_key = f"token:blacklist:{jti}"
        if await redis.exists(blacklist_key):
            # Security event: attempt to use revoked token
            await self._log_security_event(
                user_id, "revoked_token_reuse", redis
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "code": "TOKEN_REVOKED",
                    "message": "Token has been revoked, please login again"
                }
            )
        
        # 3. Validate user status
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "code": "USER_NOT_FOUND",
                    "message": "User not found"
                }
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "code": "USER_INACTIVE",
                    "message": "User account is inactive"
                }
            )
        
        # 4. Revoke old refresh token (add to blacklist)
        exp = payload.get("exp")
        ttl = exp - int(time.time())
        if ttl > 0:
            await redis.setex(
                blacklist_key,
                ttl,
                json.dumps({
                    "reason": "rotated",
                    "userId": str(user_id),
                    "revokedAt": datetime.utcnow().isoformat()
                })
            )
        
        # 5. Generate new token pair (access + refresh)
        new_tokens = self.create_tokens(user)
        
        return {
            "accessToken": new_tokens["access_token"],
            "refreshToken": new_tokens["refresh_token"],
            "expiresIn": self.access_token_expire_minutes * 60
        }
    
    async def revoke_token(
        self,
        jti: str,
        exp: int,
        redis: Redis,
        reason: str = "logout"
    ):
        """
        将 token 加入黑名单
        
        Args:
            jti: Token JTI (unique identifier)
            exp: Token expiration timestamp
            redis: Redis client
            reason: Revocation reason (logout, security, admin_revoke)
        """
        ttl = exp - int(time.time())
        if ttl > 0:
            await redis.setex(
                f"token:blacklist:{jti}",
                ttl,
                json.dumps({
                    "reason": reason,
                    "revokedAt": datetime.utcnow().isoformat()
                })
            )
    
    async def _log_security_event(
        self,
        user_id: str,
        event_type: str,
        redis: Redis,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        记录安全事件
        
        Args:
            user_id: User ID
            event_type: Event type (e.g., revoked_token_reuse)
            redis: Redis client
            metadata: Additional event metadata
        """
        event_key = f"security:events:{user_id}:{datetime.utcnow().date().isoformat()}"
        event_data = {
            "type": event_type,
            "timestamp": datetime.utcnow().isoformat(),
            "metadata": metadata or {}
        }
        
        # Store event in Redis list (can analyze later)
        await redis.rpush(event_key, json.dumps(event_data))
        await redis.expire(event_key, 86400 * 30)  # 30 days TTL

