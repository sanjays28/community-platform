"""Tests for ticket W1-S0-01: the only endpoint is GET /v1/health."""

from fastapi.testclient import TestClient

from app.main import app


def test_w1_s0_01_health_returns_ok(client: TestClient) -> None:
    response = client.get("/v1/health")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/json")
    assert response.json() == {"status": "ok"}


def test_w1_s0_01_health_needs_no_login_and_no_society(client: TestClient) -> None:
    # No Authorization header, no society header, no cookies.
    response = client.get("/v1/health", headers={})
    assert response.status_code == 200


def test_w1_s0_01_health_is_only_under_v1(client: TestClient) -> None:
    assert client.get("/health").status_code == 404


def test_w1_s0_01_health_body_has_no_version_or_secrets(client: TestClient) -> None:
    body = client.get("/v1/health").json()
    assert list(body.keys()) == ["status"]


def test_w1_s0_01_docs_and_openapi_urls_are_off(client: TestClient) -> None:
    for path in ("/docs", "/redoc", "/openapi.json"):
        assert client.get(path).status_code == 404, path


def test_w1_s0_01_health_not_in_openapi_contract() -> None:
    # The approved contract (docs/04-specs/api/openapi.yaml) must stay unchanged.
    assert "/v1/health" not in app.openapi()["paths"]
