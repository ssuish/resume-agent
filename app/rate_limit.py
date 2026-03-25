import time
from dataclasses import dataclass
from typing import Final

import anyio
from fastapi import HTTPException, status


@dataclass
class _Bucket:
    tokens: float
    last_ts: float


class InMemoryTokenBucketLimiter:
    """
    Best-effort per-instance rate limiter.

    Notes:
    - Works only within a single Cloud Run instance (no shared state).
    - Intended for demo safety, not strong abuse prevention.
    """

    _REFILL_EPS: Final[float] = 1e-9

    def __init__(self, *, rps: float, burst: int) -> None:
        if rps <= 0:
            raise ValueError("rps must be > 0")
        if burst <= 0:
            raise ValueError("burst must be > 0")
        self._rps = float(rps)
        self._burst = float(burst)
        self._buckets: dict[str, _Bucket] = {}
        self._lock = anyio.Lock()

    async def check(self, key: str) -> None:
        now = time.monotonic()
        async with self._lock:
            bucket = self._buckets.get(key)
            if bucket is None:
                bucket = _Bucket(tokens=self._burst, last_ts=now)
                self._buckets[key] = bucket

            elapsed = max(0.0, now - bucket.last_ts)
            refill = elapsed * self._rps
            if refill > self._REFILL_EPS:
                bucket.tokens = min(self._burst, bucket.tokens + refill)
                bucket.last_ts = now

            if bucket.tokens < 1.0:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="rate_limited",
                )

            bucket.tokens -= 1.0
