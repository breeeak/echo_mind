"""OTP (One-Time Password) service with rate limiting and mock mode support."""
import random
import time
from typing import Optional, Dict, Any
from redis import Redis
from app.core.settings import get_settings
from app.core.logging import logger

settings = get_settings()


class OTPService:
    """Service for OTP generation, verification, and rate limiting."""
    
    def __init__(self, redis: Redis):
        self.redis = redis
        self.otp_ttl = 300  # 5 minutes
        self.rate_limit_window = 60  # 60 seconds
        self.rate_limit_daily = 86400  # 24 hours
        self.rate_limit_per_minute = 1  # 1 request per minute
        self.rate_limit_per_day = 10  # 10 requests per day
    
    def generate_code(self) -> str:
        """Generate a 6-digit OTP code."""
        if settings.otp_mock_enabled:
            return settings.otp_mock_code
        return str(random.randint(100000, 999999))
    
    def _get_otp_key(self, identifier: str, type: str) -> str:
        """Get Redis key for OTP storage."""
        return f"otp:{type}:{identifier}"
    
    def _get_rate_limit_key(self, identifier: str, type: str, window: str) -> str:
        """Get Redis key for rate limiting."""
        return f"otp:rate:{type}:{identifier}:{window}"
    
    def check_rate_limit(self, identifier: str, type: str) -> Dict[str, Any]:
        """Check if rate limit is exceeded.
        
        Returns:
            dict: {
                "allowed": bool,
                "retry_after": int (seconds, if not allowed),
                "reason": str (if not allowed)
            }
        """
        # Check per-minute rate limit
        minute_key = self._get_rate_limit_key(identifier, type, "minute")
        minute_count = self.redis.get(minute_key)
        
        if minute_count and int(minute_count) >= self.rate_limit_per_minute:
            ttl = self.redis.ttl(minute_key)
            return {
                "allowed": False,
                "retry_after": ttl if ttl > 0 else self.rate_limit_window,
                "reason": "请求过于频繁，请稍后再试"
            }
        
        # Check daily rate limit
        daily_key = self._get_rate_limit_key(identifier, type, "daily")
        daily_count = self.redis.get(daily_key)
        
        if daily_count and int(daily_count) >= self.rate_limit_per_day:
            ttl = self.redis.ttl(daily_key)
            return {
                "allowed": False,
                "retry_after": ttl if ttl > 0 else self.rate_limit_daily,
                "reason": "今日验证码请求次数已达上限"
            }
        
        return {"allowed": True}
    
    def increment_rate_limit(self, identifier: str, type: str) -> None:
        """Increment rate limit counters."""
        minute_key = self._get_rate_limit_key(identifier, type, "minute")
        daily_key = self._get_rate_limit_key(identifier, type, "daily")
        
        # Increment minute counter
        pipe = self.redis.pipeline()
        pipe.incr(minute_key)
        pipe.expire(minute_key, self.rate_limit_window)
        
        # Increment daily counter
        pipe.incr(daily_key)
        pipe.expire(daily_key, self.rate_limit_daily)
        
        pipe.execute()
    
    async def send_otp(self, identifier: str, type: str) -> Dict[str, Any]:
        """Send OTP code to phone or email.
        
        Args:
            identifier: Phone number or email address
            type: "phone" or "email"
        
        Returns:
            dict: {
                "message": str,
                "expires_in": int,
                "code": str (only in debug mode)
            }
        
        Raises:
            Exception: If rate limit exceeded
        """
        # Check rate limit
        rate_check = self.check_rate_limit(identifier, type)
        if not rate_check["allowed"]:
            raise Exception(f"RATE_LIMIT_EXCEEDED: {rate_check['reason']}")
        
        # Generate code
        code = self.generate_code()
        
        # Store in Redis
        otp_key = self._get_otp_key(identifier, type)
        self.redis.setex(otp_key, self.otp_ttl, code)
        
        # Increment rate limit
        self.increment_rate_limit(identifier, type)
        
        # Send OTP (mock mode or real)
        if settings.otp_mock_enabled:
            # Mock mode: Log to console with highlighting
            logger.info(f"""
{'='*60}
🔐 验证码登录 - 开发模式
{'='*60}
类型: {'手机号' if type == 'phone' else '邮箱'}
接收方: {identifier}
验证码: {code}
有效期: {self.otp_ttl // 60} 分钟
{'='*60}
""")
            return {
                "message": "验证码已发送（开发模式）",
                "expires_in": self.otp_ttl,
                "code": code if settings.debug else None
            }
        else:
            # Production mode: Send real SMS/Email
            if type == "phone":
                await self._send_sms(identifier, code)
            elif type == "email":
                await self._send_email(identifier, code)
            
            return {
                "message": "验证码已发送",
                "expires_in": self.otp_ttl
            }
    
    async def _send_sms(self, phone: str, code: str) -> None:
        """Send SMS with OTP code (to be implemented with real SMS provider)."""
        # TODO: Integrate with Aliyun SMS or Tencent Cloud SMS
        logger.info(f"Sending SMS to {phone}: {code}")
        pass
    
    async def _send_email(self, email: str, code: str) -> None:
        """Send email with OTP code (to be implemented with real email provider)."""
        # TODO: Integrate with SendGrid or SMTP
        logger.info(f"Sending email to {email}: {code}")
        pass
    
    def verify_otp(self, identifier: str, type: str, code: str) -> Dict[str, Any]:
        """Verify OTP code.
        
        Args:
            identifier: Phone number or email address
            type: "phone" or "email"
            code: OTP code to verify
        
        Returns:
            dict: {
                "valid": bool,
                "reason": str (if invalid)
            }
        """
        otp_key = self._get_otp_key(identifier, type)
        stored_code = self.redis.get(otp_key)
        
        if not stored_code:
            return {
                "valid": False,
                "reason": "验证码已过期或不存在"
            }
        
        # Handle bytes vs string comparison (Redis may return bytes)
        stored_code_str = stored_code.decode('utf-8') if isinstance(stored_code, bytes) else stored_code
        
        if stored_code_str != code:
            return {
                "valid": False,
                "reason": "验证码错误"
            }
        
        # Delete OTP after successful verification (one-time use)
        self.redis.delete(otp_key)
        
        return {"valid": True}

