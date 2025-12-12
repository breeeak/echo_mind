"""Unit tests for JWT service."""
import pytest
from datetime import datetime, timedelta
from jose import jwt
from app.services.jwt import JWTService
from app.models.user import User
from uuid import uuid4


class TestJWTService:
    """Test JWT service functionality."""
    
    @pytest.fixture
    def jwt_service(self):
        """Create JWT service instance."""
        return JWTService()
    
    @pytest.fixture
    def test_user(self):
        """Create test user."""
        return User(
            id=uuid4(),
            phone="13800138000",
            email=None,
            role="free",
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
    
    def test_create_access_token(self, jwt_service, test_user):
        """Test access token creation."""
        token = jwt_service.create_access_token(test_user)
        
        assert token is not None
        assert isinstance(token, str)
        
        # Decode and verify payload
        payload = jwt.decode(token, jwt_service.secret_key, algorithms=[jwt_service.algorithm])
        assert payload["sub"] == str(test_user.id)
        assert payload["role"] == test_user.role
        assert payload["type"] == "access"
        assert "jti" in payload
    
    def test_create_refresh_token(self, jwt_service, test_user):
        """Test refresh token creation."""
        token = jwt_service.create_refresh_token(test_user)
        
        assert token is not None
        assert isinstance(token, str)
        
        # Decode and verify payload
        payload = jwt.decode(token, jwt_service.secret_key, algorithms=[jwt_service.algorithm])
        assert payload["sub"] == str(test_user.id)
        assert payload["type"] == "refresh"
        assert "jti" in payload
    
    def test_create_tokens(self, jwt_service, test_user):
        """Test creating both tokens."""
        tokens = jwt_service.create_tokens(test_user)
        
        assert "access_token" in tokens
        assert "refresh_token" in tokens
        assert tokens["access_token"] != tokens["refresh_token"]
    
    def test_verify_token_valid(self, jwt_service, test_user):
        """Test verifying valid token."""
        token = jwt_service.create_access_token(test_user)
        payload = jwt_service.verify_token(token)
        
        assert payload is not None
        assert payload["sub"] == str(test_user.id)
    
    def test_verify_token_invalid(self, jwt_service):
        """Test verifying invalid token."""
        payload = jwt_service.verify_token("invalid_token")
        assert payload is None
    
    def test_verify_token_expired(self, jwt_service, test_user):
        """Test verifying expired token."""
        # Create token that expires immediately
        now = datetime.utcnow()
        expired_payload = {
            "sub": str(test_user.id),
            "exp": now - timedelta(seconds=1),
            "iat": now,
        }
        expired_token = jwt.encode(expired_payload, jwt_service.secret_key, algorithm=jwt_service.algorithm)
        
        payload = jwt_service.verify_token(expired_token)
        assert payload is None
    
    def test_refresh_access_token(self, jwt_service, test_user):
        """Test refreshing access token with user object."""
        new_access_token = jwt_service.refresh_access_token(test_user)
        
        assert new_access_token is not None
        
        # Verify new access token
        payload = jwt_service.verify_token(new_access_token)
        assert payload["sub"] == str(test_user.id)
        assert payload["type"] == "access"
        assert payload["role"] == test_user.role


@pytest.mark.asyncio
class TestJWTTokenRefresh:
    """Test JWT token refresh with blacklist and rotation."""
    
    @pytest.fixture
    def jwt_service(self):
        """Create JWT service instance."""
        return JWTService()
    
    @pytest.fixture
    def test_user(self):
        """Create test user."""
        return User(
            id=uuid4(),
            phone="13800138000",
            email=None,
            role="free",
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
    
    @pytest.fixture
    async def mock_redis(self, mocker):
        """Create mock Redis client."""
        redis_mock = mocker.AsyncMock()
        redis_mock.exists = mocker.AsyncMock(return_value=False)
        redis_mock.setex = mocker.AsyncMock(return_value=True)
        return redis_mock
    
    @pytest.fixture
    def mock_db(self, mocker, test_user):
        """Create mock database session."""
        db_mock = mocker.Mock()
        query_mock = mocker.Mock()
        query_mock.filter.return_value.first.return_value = test_user
        db_mock.query.return_value = query_mock
        return db_mock
    
    async def test_refresh_tokens_success(self, jwt_service, test_user, mock_redis, mock_db):
        """Test successful token refresh with rotation."""
        # Create initial refresh token
        initial_refresh_token = jwt_service.create_refresh_token(test_user)
        
        # Refresh tokens
        result = await jwt_service.refresh_tokens(initial_refresh_token, mock_redis, mock_db)
        
        # Verify response structure
        assert "accessToken" in result
        assert "refreshToken" in result
        assert "expiresIn" in result
        
        # Verify tokens are different from initial
        assert result["refreshToken"] != initial_refresh_token
        
        # Verify old refresh token was blacklisted
        mock_redis.setex.assert_called()
    
    async def test_refresh_tokens_blacklisted_token(self, jwt_service, test_user, mock_redis, mock_db):
        """Test refresh fails with blacklisted token."""
        # Create refresh token
        refresh_token = jwt_service.create_refresh_token(test_user)
        
        # Mock token in blacklist
        mock_redis.exists = pytest.AsyncMock(return_value=True)
        
        # Attempt refresh should raise HTTPException
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await jwt_service.refresh_tokens(refresh_token, mock_redis, mock_db)
        
        assert exc_info.value.status_code == 401
    
    async def test_refresh_tokens_expired_token(self, jwt_service, test_user, mock_redis, mock_db):
        """Test refresh fails with expired token."""
        # Create expired refresh token
        now = datetime.utcnow()
        expired_payload = {
            "sub": str(test_user.id),
            "jti": str(uuid4()),
            "exp": now - timedelta(seconds=1),
            "iat": now,
            "type": "refresh"
        }
        expired_token = jwt.encode(expired_payload, jwt_service.secret_key, algorithm=jwt_service.algorithm)
        
        # Attempt refresh should raise HTTPException
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await jwt_service.refresh_tokens(expired_token, mock_redis, mock_db)
        
        assert exc_info.value.status_code == 401
    
    async def test_refresh_tokens_inactive_user(self, jwt_service, test_user, mock_redis, mock_db):
        """Test refresh fails when user is inactive."""
        # Create refresh token
        refresh_token = jwt_service.create_refresh_token(test_user)
        
        # Mock inactive user
        inactive_user = User(
            id=test_user.id,
            phone=test_user.phone,
            role=test_user.role,
            is_active=False,
            created_at=test_user.created_at,
            updated_at=test_user.updated_at
        )
        mock_db.query.return_value.filter.return_value.first.return_value = inactive_user
        
        # Attempt refresh should raise HTTPException
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await jwt_service.refresh_tokens(refresh_token, mock_redis, mock_db)
        
        assert exc_info.value.status_code == 401
    
    async def test_refresh_tokens_user_not_found(self, jwt_service, test_user, mock_redis, mock_db):
        """Test refresh fails when user not found."""
        # Create refresh token
        refresh_token = jwt_service.create_refresh_token(test_user)
        
        # Mock user not found
        mock_db.query.return_value.filter.return_value.first.return_value = None
        
        # Attempt refresh should raise HTTPException
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await jwt_service.refresh_tokens(refresh_token, mock_redis, mock_db)
        
        assert exc_info.value.status_code == 401
    
    async def test_revoke_token(self, jwt_service, test_user, mock_redis):
        """Test revoking a token adds it to blacklist."""
        # Create token
        token = jwt_service.create_access_token(test_user)
        payload = jwt_service.verify_token(token)
        jti = payload["jti"]
        exp = payload["exp"]
        
        # Revoke token
        await jwt_service.revoke_token(jti, exp, mock_redis, reason="logout")
        
        # Verify Redis setex was called
        mock_redis.setex.assert_called()
        call_args = mock_redis.setex.call_args
        assert f"token:blacklist:{jti}" in call_args[0]
    
    async def test_revoke_token_already_expired(self, jwt_service, test_user, mock_redis):
        """Test revoking expired token does not add to blacklist."""
        # Create expired token
        now = datetime.utcnow()
        expired_payload = {
            "sub": str(test_user.id),
            "jti": str(uuid4()),
            "exp": now - timedelta(seconds=1),
            "iat": now
        }
        
        jti = expired_payload["jti"]
        exp = int((now - timedelta(seconds=1)).timestamp())
        
        # Revoke expired token
        await jwt_service.revoke_token(jti, exp, mock_redis, reason="logout")
        
        # Verify Redis setex was NOT called (TTL <= 0)
        mock_redis.setex.assert_not_called()
