"""In-memory sliding-window rate limiter middleware for FastAPI."""

import time
from collections import defaultdict, deque

from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Enforces per-IP rate limits with stricter thresholds on public/auth routes."""

    def __init__(
        self,
        app: object,
        *,
        default_limit: int = 120,
        public_limit: int = 30,
        window_seconds: int = 60,
        enabled: bool = True,
    ) -> None:
        super().__init__(app)  # type: ignore[arg-type]
        self._default_limit = default_limit
        self._public_limit = public_limit
        self._window = window_seconds
        self._enabled = enabled
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        """Apply rate limiting and attach security headers."""
        if not self._enabled or request.url.path.startswith("/api/v1/health"):
            response = await call_next(request)
            return self._add_security_headers(response)

        client_ip = request.client.host if request.client else "unknown"
        path = request.url.path
        is_stricter = path.startswith("/api/v1/public") or path.startswith(
            "/api/v1/auth"
        )
        limit = self._public_limit if is_stricter else self._default_limit
        bucket_key = f"{client_ip}:{'strict' if is_stricter else 'default'}"

        now = time.monotonic()
        bucket = self._hits[bucket_key]
        cutoff = now - self._window
        while bucket and bucket[0] < cutoff:
            bucket.popleft()

        if len(bucket) >= limit:
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": "Rate limit exceeded. Please try again shortly."},
                headers={"Retry-After": str(self._window)},
            )

        bucket.append(now)
        response = await call_next(request)
        return self._add_security_headers(response)

    @staticmethod
    def _add_security_headers(response: Response) -> Response:
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault(
            "Referrer-Policy", "strict-origin-when-cross-origin"
        )
        return response
