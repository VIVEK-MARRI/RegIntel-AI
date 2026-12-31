"""Shared security state adapters.

Uses Redis in production when configured and an in-process fallback for local
development. The fallback is deliberately unavailable as a multi-worker
security guarantee.
"""

from __future__ import annotations

import threading
import time
from typing import Dict, Optional

from app.core.config import settings


class SecurityStateStore:
    _shared_attempts: Dict[str, int] = {}
    _shared_lockout_until: Dict[str, float] = {}
    _shared_revoked: set[str] = set()

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._attempts = self._shared_attempts
        self._lockout_until = self._shared_lockout_until
        self._revoked = self._shared_revoked
        self._redis = None
        if settings.REDIS_URL:
            try:
                import redis.asyncio as redis_async

                self._redis = redis_async.from_url(
                    settings.REDIS_URL,
                    decode_responses=True,
                )
            except ImportError:
                self._redis = None

    async def check_lockout(self, identity: str) -> Optional[int]:
        if self._redis is not None:
            until = await self._redis.get(f"regintel:lockout:{identity}")
            if until:
                remaining = int(float(until) - time.time())
                return remaining if remaining > 0 else None
            return None
        with self._lock:
            until = self._lockout_until.get(identity)
            if until is not None:
                remaining = int(until - time.time())
                return remaining if remaining > 0 else None
        return None

    async def record_failure(
        self,
        identity: str,
        *,
        max_attempts: int,
        duration_seconds: int,
    ) -> bool:
        if max_attempts <= 0:
            return False
        if self._redis is not None:
            key = f"regintel:lockout-attempts:{identity}"
            attempts = await self._redis.incr(key)
            if attempts == 1:
                await self._redis.expire(key, duration_seconds)
            if attempts >= max_attempts:
                await self._redis.set(
                    f"regintel:lockout:{identity}",
                    time.time() + duration_seconds,
                    ex=duration_seconds,
                )
                return True
            return False
        with self._lock:
            attempts = self._attempts.get(identity, 0) + 1
            self._attempts[identity] = attempts
            if attempts >= max_attempts:
                self._lockout_until[identity] = time.time() + duration_seconds
                return True
        return False

    async def reset_lockout(self, identity: str) -> None:
        if self._redis is not None:
            await self._redis.delete(
                f"regintel:lockout-attempts:{identity}",
                f"regintel:lockout:{identity}",
            )
            return
        with self._lock:
            self._attempts.pop(identity, None)
            self._lockout_until.pop(identity, None)

    async def revoke(self, jti: str) -> None:
        if not jti:
            return
        if self._redis is not None:
            await self._redis.set(f"regintel:revoked:{jti}", "1", ex=7 * 24 * 3600)
            return
        with self._lock:
            self._revoked.add(jti)

    async def is_revoked(self, jti: str) -> bool:
        if not jti:
            return False
        if self._redis is not None:
            return await self._redis.exists(f"regintel:revoked:{jti}") == 1
        with self._lock:
            return jti in self._revoked


security_state_store = SecurityStateStore()
