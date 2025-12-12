"""Unit tests for OTP service."""
import pytest
from unittest.mock import Mock, patch
from app.services.otp import OTPService


class TestOTPService:
    """Test OTP service functionality."""
    
    @pytest.fixture
    def redis_mock(self):
        """Mock Redis client."""
        redis = Mock()
        redis.get = Mock(return_value=None)
        redis.setex = Mock()
        redis.delete = Mock()
        redis.incr = Mock(return_value=1)
        redis.expire = Mock()
        redis.ttl = Mock(return_value=60)
        redis.pipeline = Mock(return_value=Mock(execute=Mock()))
        return redis
    
    @pytest.fixture
    def otp_service(self, redis_mock):
        """Create OTP service instance."""
        return OTPService(redis_mock)
    
    def test_generate_code_mock_mode(self, otp_service):
        """Test OTP code generation in mock mode."""
        with patch('app.services.otp.settings') as mock_settings:
            mock_settings.otp_mock_enabled = True
            mock_settings.otp_mock_code = "123456"
            
            code = otp_service.generate_code()
            assert code == "123456"
    
    def test_generate_code_production_mode(self, otp_service):
        """Test OTP code generation in production mode."""
        with patch('app.services.otp.settings') as mock_settings:
            mock_settings.otp_mock_enabled = False
            
            code = otp_service.generate_code()
            assert len(code) == 6
            assert code.isdigit()
    
    def test_check_rate_limit_allowed(self, otp_service, redis_mock):
        """Test rate limit check when allowed."""
        redis_mock.get = Mock(return_value=None)
        
        result = otp_service.check_rate_limit("13800138000", "phone")
        
        assert result["allowed"] is True
    
    def test_check_rate_limit_minute_exceeded(self, otp_service, redis_mock):
        """Test rate limit check when minute limit exceeded."""
        redis_mock.get = Mock(side_effect=["2", None])  # minute exceeded, daily ok
        redis_mock.ttl = Mock(return_value=45)
        
        result = otp_service.check_rate_limit("13800138000", "phone")
        
        assert result["allowed"] is False
        assert result["retry_after"] == 45
        assert "频繁" in result["reason"]
    
    def test_check_rate_limit_daily_exceeded(self, otp_service, redis_mock):
        """Test rate limit check when daily limit exceeded."""
        redis_mock.get = Mock(side_effect=[None, "11"])  # minute ok, daily exceeded
        redis_mock.ttl = Mock(return_value=3600)
        
        result = otp_service.check_rate_limit("13800138000", "phone")
        
        assert result["allowed"] is False
        assert "今日" in result["reason"]
    
    @pytest.mark.asyncio
    async def test_send_otp_mock_mode(self, otp_service, redis_mock):
        """Test sending OTP in mock mode."""
        with patch('app.services.otp.settings') as mock_settings:
            mock_settings.otp_mock_enabled = True
            mock_settings.otp_mock_code = "123456"
            mock_settings.debug = True
        
        result = await otp_service.send_otp("13800138000", "phone")
        
        assert result["message"] == "验证码已发送（开发模式）"
        assert result["expires_in"] == 300
        assert result["code"] == "123456"
        redis_mock.setex.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_send_otp_rate_limit_exceeded(self, otp_service, redis_mock):
        """Test sending OTP when rate limit exceeded."""
        redis_mock.get = Mock(return_value="2")  # Rate limit exceeded
        
        with pytest.raises(Exception) as exc_info:
            await otp_service.send_otp("13800138000", "phone")
        
        assert "RATE_LIMIT_EXCEEDED" in str(exc_info.value)
    
    def test_verify_otp_success(self, otp_service, redis_mock):
        """Test successful OTP verification."""
        redis_mock.get = Mock(return_value="123456")
        
        result = otp_service.verify_otp("13800138000", "phone", "123456")
        
        assert result["valid"] is True
        redis_mock.delete.assert_called_once()
    
    def test_verify_otp_success_bytes(self, otp_service, redis_mock):
        """Test successful OTP verification when Redis returns bytes."""
        redis_mock.get = Mock(return_value=b"123456")
        
        result = otp_service.verify_otp("13800138000", "phone", "123456")
        
        assert result["valid"] is True
        redis_mock.delete.assert_called_once()
    
    def test_verify_otp_expired(self, otp_service, redis_mock):
        """Test OTP verification when code expired."""
        redis_mock.get = Mock(return_value=None)
        
        result = otp_service.verify_otp("13800138000", "phone", "123456")
        
        assert result["valid"] is False
        assert "过期" in result["reason"]
    
    def test_verify_otp_incorrect(self, otp_service, redis_mock):
        """Test OTP verification with incorrect code."""
        redis_mock.get = Mock(return_value="123456")
        
        result = otp_service.verify_otp("13800138000", "phone", "654321")
        
        assert result["valid"] is False
        assert "错误" in result["reason"]
    
    def test_verify_otp_incorrect_bytes(self, otp_service, redis_mock):
        """Test OTP verification with incorrect code when Redis returns bytes."""
        redis_mock.get = Mock(return_value=b"123456")
        
        result = otp_service.verify_otp("13800138000", "phone", "654321")
        
        assert result["valid"] is False
        assert "错误" in result["reason"]

