"""Quota management service for tracking daily usage limits."""
from datetime import datetime
from typing import Dict
from redis import Redis


class QuotaService:
    """Service for managing user quotas."""
    
    def __init__(self, redis: Redis):
        self.redis = redis
        self.default_free_quota = 10  # Free users get 10 AI scores per day
        self.default_vip_quota = 100  # VIP users get 100 AI scores per day
    
    def _get_quota_key(self, user_id: str) -> str:
        """Get Redis key for daily quota."""
        today = datetime.utcnow().strftime("%Y-%m-%d")
        return f"quota:daily:{user_id}:{today}"
    
    def _get_default_quota(self, role: str) -> int:
        """Get default quota based on user role."""
        if role == "vip":
            return self.default_vip_quota
        return self.default_free_quota
    
    def get_quota(self, user_id: str, role: str = "free") -> Dict[str, int]:
        """Get current quota status for a user.
        
        Returns:
            dict: {
                "total": int,
                "used": int,
                "remaining": int
            }
        """
        quota_key = self._get_quota_key(user_id)
        used = self.redis.get(quota_key)
        
        total = self._get_default_quota(role)
        used = int(used) if used else 0
        remaining = max(0, total - used)
        
        return {
            "total": total,
            "used": used,
            "remaining": remaining
        }
    
    def init_quota(self, user_id: str, role: str = "free") -> Dict[str, int]:
        """Initialize quota for a new user or new day.
        
        Returns:
            dict: {
                "total": int,
                "used": int,
                "remaining": int
            }
        """
        quota_key = self._get_quota_key(user_id)
        
        # Check if quota already exists
        if not self.redis.exists(quota_key):
            # Initialize with 0 used
            self.redis.setex(quota_key, 86400, 0)  # Expire after 24 hours
        
        return self.get_quota(user_id, role)
    
    def use_quota(self, user_id: str, amount: int = 1) -> bool:
        """Use quota (decrement remaining).
        
        Returns:
            bool: True if quota was available and used, False if insufficient
        """
        quota_key = self._get_quota_key(user_id)
        
        # Increment used count
        new_used = self.redis.incr(quota_key, amount)
        
        # Set expiry if this is the first increment
        if new_used == amount:
            self.redis.expire(quota_key, 86400)
        
        return True
    
    def check_quota(self, user_id: str, role: str = "free") -> bool:
        """Check if user has remaining quota.
        
        Returns:
            bool: True if quota available, False otherwise
        """
        quota = self.get_quota(user_id, role)
        return quota["remaining"] > 0



