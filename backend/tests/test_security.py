import logging
from uuid import uuid4


def test_cors_preflight_allows_localhost(test_client):
  response = test_client.options(
    "/api/v1/health",
    headers={
      "Origin": "http://localhost:5173",
      "Access-Control-Request-Method": "GET",
    },
  )
  assert response.status_code in {200, 204}
  assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_security_headers_are_set(test_client):
  response = test_client.get("/api/v1/health")
  headers = response.headers
  assert headers["Strict-Transport-Security"].startswith("max-age=")
  assert headers["X-Content-Type-Options"].lower() == "nosniff"
  assert headers["X-Frame-Options"].upper() == "DENY"
  assert "Content-Security-Policy" in headers


def test_request_logging_includes_request_metadata(test_client, caplog):
  request_id = f"req-{uuid4()}"
  op_id = f"op-{uuid4()}"
  caplog.set_level(logging.INFO)

  response = test_client.get(
    "/api/v1/health", headers={"X-Request-Id": request_id, "X-Op-Id": op_id}
  )
  assert response.status_code == 200

  record = next(r for r in caplog.records if r.name == "app.request")
  assert record.request_id == request_id
  assert record.op_id == op_id
  assert record.path == "/api/v1/health"
  assert record.method == "GET"
  assert isinstance(record.duration_ms, float)

