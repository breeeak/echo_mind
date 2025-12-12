from uuid import uuid4

from fastapi import status


def test_health_generates_request_id(test_client):
  response = test_client.get("/api/v1/health")
  assert response.status_code == status.HTTP_200_OK
  data = response.json()
  assert data["status"] == "ok"
  assert data["request_id"]
  assert response.headers["X-Request-Id"] == data["request_id"]


def test_health_respects_existing_request_id(test_client):
  existing = f"req-{uuid4()}"
  response = test_client.get("/api/v1/health", headers={"X-Request-Id": existing})
  assert response.status_code == status.HTTP_200_OK
  assert response.headers["X-Request-Id"] == existing


def test_health_captures_op_id_when_provided(test_client):
  op_id = f"op-{uuid4()}"
  response = test_client.get("/api/v1/health", headers={"X-Op-Id": op_id})
  assert response.status_code == status.HTTP_200_OK
  assert response.headers["X-Op-Id"] == op_id




