from collections import defaultdict, deque
import threading
import time
from fastapi import HTTPException, Request, status

_lock = threading.Lock()
_buckets: dict[str, deque[float]] = defaultdict(deque)


def reset_rate_limiter() -> None:
    """Clear in-memory rate-limit buckets (used in automated tests)."""
    with _lock:
        _buckets.clear()


def rate_limit(max_requests: int = 15, window_seconds: int = 60, key_prefix: str = "auth"):
    """FastAPI dependency enforcing an in-memory sliding-window rate limit per client IP."""

    def _dependency(request: Request) -> None:
        client_host = request.client.host if request.client else "unknown"
        bucket_key = f"{key_prefix}:{client_host}"
        now = time.monotonic()
        cutoff = now - window_seconds

        with _lock:
            q = _buckets[bucket_key]
            while q and q[0] <= cutoff:
                q.popleft()
            if len(q) >= max_requests:
                retry_after = max(1, int(window_seconds - (now - q[0])))
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many requests. Please wait a moment and try again.",
                    headers={"Retry-After": str(retry_after)},
                )
            q.append(now)

    return _dependency
