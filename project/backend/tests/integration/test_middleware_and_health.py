"""Integration tests for security headers, HTTP request logging, rate limiting, and DB health."""

import logging

from fastapi.testclient import TestClient

from app.core.config import settings
from app.models.user import User


def test_health_check_verifies_database(client: TestClient) -> None:
    """Verify GET /health returns 200 and reports connected database status."""
    response = client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["database"] == "connected"


def test_security_headers_present(client: TestClient) -> None:
    """Verify HTTP security hardening headers are returned on responses."""
    response = client.get("/health")

    assert response.status_code == 200
    assert response.headers.get("X-Content-Type-Options") == "nosniff"
    assert response.headers.get("X-Frame-Options") == "DENY"
    assert response.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"


def test_request_logging_middleware_emits_structured_context(client: TestClient, caplog) -> None:
    """Verify RequestLoggingMiddleware emits INFO logs with method, path, status, duration."""
    with caplog.at_level(logging.INFO, logger="app.http"):
        response = client.get("/health")

    assert response.status_code == 200
    http_records = [r for r in caplog.records if r.name == "app.http"]
    assert len(http_records) >= 1

    extra = getattr(http_records[-1], "extra", {})
    assert extra["method"] == "GET"
    assert extra["path"] == "/health"
    assert extra["status_code"] == 200
    assert "duration_ms" in extra


def test_login_rate_limiter_blocks_excessive_attempts(
    client: TestClient, sample_user: User
) -> None:
    """Verify LoginRateLimitMiddleware returns 429 after max failed attempts."""
    payload = {
        "email": sample_user.email,
        "password": "WrongPassword123!",
    }

    for _ in range(settings.LOGIN_RATE_LIMIT_MAX_REQUESTS):
        res = client.post("/api/v1/auth/login", json=payload)
        assert res.status_code == 401

    blocked = client.post("/api/v1/auth/login", json=payload)
    assert blocked.status_code == 429
    data = blocked.json()
    assert data["code"] == "rate_limit_exceeded"
    assert "Retry-After" in blocked.headers
