"""Integration tests for authentication endpoints."""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.api.v1.deps import get_db, get_redis
from unittest.mock import Mock, patch


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def mock_db():
    """Mock database session."""
    return Mock()


@pytest.fixture
def mock_redis():
    """Mock Redis client."""
    redis = Mock()
    redis.get = Mock(return_value=None)
    redis.setex = Mock()
    redis.delete = Mock()
    redis.incr = Mock(return_value=1)
    redis.expire = Mock()
    redis.exists = Mock(return_value=False)
    redis.pipeline = Mock(return_value=Mock(execute=Mock()))
    return redis


class TestAuthEndpoints:
    """Test authentication endpoints."""
    
    @patch('app.services.otp.settings')
    def test_send_otp_success(self, mock_settings, client, mock_redis):
        """Test successful OTP sending."""
        mock_settings.otp_mock_enabled = True
        mock_settings.otp_mock_code = "123456"
        mock_settings.debug = True
        
        app.dependency_overrides[get_redis] = lambda: mock_redis
        
        response = client.post(
            "/api/v1/auth/send-otp",
            json={"type": "phone", "identifier": "13800138000"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "requestId" in data
        assert data["data"]["message"] == "验证码已发送（开发模式）"
        assert data["data"]["code"] == "123456"
        
        app.dependency_overrides.clear()
    
    def test_send_otp_invalid_phone(self, client):
        """Test sending OTP with invalid phone number."""
        response = client.post(
            "/api/v1/auth/send-otp",
            json={"type": "phone", "identifier": "123"}
        )
        
        assert response.status_code == 422  # Validation error
    
    @patch('app.services.otp.OTPService.verify_otp')
    @patch('app.services.user.UserService.get_or_create_user')
    def test_verify_otp_success(self, mock_get_user, mock_verify, client, mock_redis, mock_db):
        """Test successful OTP verification and login."""
        from app.models.user import User
        from uuid import uuid4
        from datetime import datetime
        
        # Mock OTP verification
        mock_verify.return_value = {"valid": True}
        
        # Mock user
        test_user = User(
            id=uuid4(),
            phone="13800138000",
            email=None,
            role="free",
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        mock_get_user.return_value = test_user
        
        app.dependency_overrides[get_redis] = lambda: mock_redis
        app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.post(
            "/api/v1/auth/verify-otp",
            json={
                "type": "phone",
                "identifier": "13800138000",
                "code": "123456"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "access_token" in data["data"]
        assert "refresh_token" in data["data"]
        assert "user" in data["data"]
        assert "quota" in data["data"]
        
        app.dependency_overrides.clear()
    
    @patch('app.services.otp.OTPService.verify_otp')
    def test_verify_otp_invalid_code(self, mock_verify, client, mock_redis, mock_db):
        """Test OTP verification with invalid code."""
        mock_verify.return_value = {"valid": False, "reason": "验证码错误"}
        
        app.dependency_overrides[get_redis] = lambda: mock_redis
        app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.post(
            "/api/v1/auth/verify-otp",
            json={
                "type": "phone",
                "identifier": "13800138000",
                "code": "654321"
            }
        )
        
        assert response.status_code == 401
        data = response.json()
        assert "error" in data
        assert data["error"]["code"] == "INVALID_OTP"
        
        app.dependency_overrides.clear()
    
    @patch('app.services.user.UserService.get_or_create_test_user')
    @patch('app.core.settings.get_settings')
    def test_password_login_success(self, mock_settings_func, mock_get_user, client, mock_redis, mock_db):
        """Test successful password login."""
        from app.models.user import User
        from uuid import uuid4
        from datetime import datetime
        
        # Mock settings
        mock_settings = Mock()
        mock_settings.debug = True
        mock_settings.auth_mode = "both"
        mock_settings.test_accounts = {
            "13800138000": {"password": "test123", "role": "free"}
        }
        mock_settings_func.return_value = mock_settings
        
        # Mock user
        test_user = User(
            id=uuid4(),
            phone="13800138000",
            email=None,
            role="free",
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        mock_get_user.return_value = test_user
        
        app.dependency_overrides[get_redis] = lambda: mock_redis
        app.dependency_overrides[get_db] = lambda: mock_db
        
        with patch('app.api.v1.auth.settings', mock_settings):
            response = client.post(
                "/api/v1/auth/password/login",
                json={
                    "identifier": "13800138000",
                    "password": "test123"
                }
            )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "access_token" in data["data"]
        assert "user" in data["data"]
        
        app.dependency_overrides.clear()
    
    @patch('app.core.settings.get_settings')
    def test_password_login_wrong_password(self, mock_settings_func, client, mock_redis, mock_db):
        """Test password login with wrong password."""
        mock_settings = Mock()
        mock_settings.debug = True
        mock_settings.auth_mode = "both"
        mock_settings.test_accounts = {
            "13800138000": {"password": "test123", "role": "free"}
        }
        mock_settings_func.return_value = mock_settings
        
        app.dependency_overrides[get_redis] = lambda: mock_redis
        app.dependency_overrides[get_db] = lambda: mock_db
        
        with patch('app.api.v1.auth.settings', mock_settings):
            response = client.post(
                "/api/v1/auth/password/login",
                json={
                    "identifier": "13800138000",
                    "password": "wrongpassword"
                }
            )
        
        assert response.status_code == 401
        data = response.json()
        assert "error" in data
        
        app.dependency_overrides.clear()
    
    @patch('app.services.user.UserService.get_user_by_id')
    def test_refresh_token_success(self, mock_get_user, client, mock_db):
        """Test successful token refresh."""
        from app.models.user import User
        from app.services.jwt import JWTService
        from uuid import uuid4
        from datetime import datetime
        
        # Create test user and refresh token
        test_user = User(
            id=uuid4(),
            phone="13800138000",
            email=None,
            role="free",
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        jwt_service = JWTService()
        refresh_token = jwt_service.create_refresh_token(test_user)
        
        mock_get_user.return_value = test_user
        app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": refresh_token}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "access_token" in data["data"]
        assert "refresh_token" in data["data"]
        
        app.dependency_overrides.clear()



