from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_docker_compose_exists_with_services():
  compose_file = ROOT / "docker-compose.yml"
  assert compose_file.exists(), "docker-compose.yml should exist at repo root"

  content = compose_file.read_text()
  assert "services:" in content
  for service in ("api:", "postgres:", "redis:"):
    assert service in content


def test_backend_env_example_has_required_keys():
  env_example = ROOT / "backend/.env.example"
  assert env_example.exists(), "backend/.env.example must be provided"

  text = env_example.read_text()
  for key in (
    "APP_ENV",
    "API_HOST",
    "API_PORT",
    "DATABASE_URL",
    "REDIS_URL",
    "REQUEST_ID_HEADER",
    "OP_ID_HEADER",
    "CORS_ORIGINS",
  ):
    assert f"{key}=" in text

