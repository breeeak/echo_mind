from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator


class Settings(BaseSettings):
  app_env: str = "local"
  api_host: str = "0.0.0.0"
  api_port: int = 8000
  database_url: str = "postgresql+psycopg2://postgres:postgres@postgres:5432/echomind"
  redis_url: str = "redis://redis:6379/0"
  request_id_header: str = "X-Request-Id"
  op_id_header: str = "X-Op-Id"
  cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173", "http://localhost"])
  
  # JWT Settings
  jwt_secret_key: str = "your-secret-key-change-in-production"
  jwt_algorithm: str = "HS256"
  jwt_access_token_expire_minutes: int = 30
  jwt_refresh_token_expire_days: int = 7
  
  # Auth Mode Settings
  auth_mode: str = "both"  # otp | password | both
  otp_mock_enabled: bool = True
  otp_mock_code: str = "123456"
  debug: bool = True
  
  # Test Accounts (for development only)
  test_accounts: dict[str, dict] = Field(default_factory=lambda: {
    "13800138000": {"password": "test123", "role": "free"},
    "vip@echomind.com": {"password": "vip123", "role": "vip"},
    "admin@echomind.com": {"password": "admin123", "role": "admin"}
  })

  model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

  @field_validator("cors_origins", mode="before")
  @classmethod
  def split_origins(cls, value: str | list[str]) -> list[str]:
    if isinstance(value, str):
      return [origin.strip() for origin in value.split(",") if origin.strip()]
    return value


def get_settings() -> Settings:
  return Settings()

