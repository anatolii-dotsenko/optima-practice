"""HTTP security, structured request logging, and rate limiting middleware."""

import logging
import math
import threading
import time
from collections import defaultdict, deque
from typing import Callable, Deque, Dict, Tuple

from fastapi import Request, Response, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import settings

http_logger = logging.getLogger("app.http")


class SlidingWindowRateLimiter:
    """Thread-safe in-memory sliding window rate limiter keyed by client identifier."""

    def __init__(self, max_requests: int, window_seconds: int) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._requests: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def is_allowed(self, key: str) -> Tuple[bool, int]:
        """Check whether a request from key is permitted and return retry-after seconds."""
        now = time.monotonic()
        cutoff = now - self.window_seconds

        with self._lock:
            timestamps = self._requests[key]
            while timestamps and timestamps[0] <= cutoff:
                timestamps.popleft()

            if len(timestamps) >= self.max_requests:
                retry_after = max(1, math.ceil(timestamps[0] + self.window_seconds - now))
                return False, retry_after

            timestamps.append(now)
            return True, 0

    def reset(self) -> None:
        """Clear all tracked request timestamps (used between isolated tests)."""
        with self._lock:
            self._requests.clear()


login_rate_limiter = SlidingWindowRateLimiter(
    max_requests=settings.LOGIN_RATE_LIMIT_MAX_REQUESTS,
    window_seconds=settings.LOGIN_RATE_LIMIT_WINDOW_SECONDS,
)


def _get_client_ip(request: Request) -> str:
    """Extract client IP address respecting proxy forwarding headers."""
    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Attach standard HTTP security hardening headers to all responses."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault(
            "Permissions-Policy", "geolocation=(), microphone=(), camera=()"
        )
        return response


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Emit structured JSON logs for every processed HTTP request."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = round((time.perf_counter() - start) * 1000, 2)

        log_payload = {
            "extra": {
                "method": request.method,
                "path": request.url.path,
                "client_ip": _get_client_ip(request),
                "status_code": response.status_code,
                "duration_ms": duration_ms,
            }
        }
        if response.status_code >= 500:
            http_logger.error("HTTP request failed with server error", extra=log_payload)
        elif response.status_code >= 400:
            http_logger.warning("HTTP request failed with client error", extra=log_payload)
        else:
            http_logger.info("HTTP request processed", extra=log_payload)
        return response


class LoginRateLimitMiddleware(BaseHTTPMiddleware):
    """Enforce brute-force rate limiting on the login endpoint."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        login_path = f"{settings.API_V1_STR}/auth/login"
        if request.method == "POST" and request.url.path == login_path:
            allowed, retry_after = login_rate_limiter.is_allowed(_get_client_ip(request))
            if not allowed:
                return JSONResponse(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    content={
                        "code": "rate_limit_exceeded",
                        "message": "Too many login attempts. Please try again later.",
                        "details": {"retry_after_seconds": retry_after},
                    },
                    headers={"Retry-After": str(retry_after)},
                )

        return await call_next(request)
