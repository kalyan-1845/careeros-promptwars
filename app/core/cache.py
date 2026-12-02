"""Bounded thread-safe LRU TTL cache implementation."""

from collections import OrderedDict
import threading
import time
from typing import Generic, TypeVar

T = TypeVar("T")


class TTLCache(Generic[T]):
    """Generic bounded LRU cache with per-entry time-to-live expiration."""

    def __init__(self, max_entries: int = 128, ttl_seconds: int = 300) -> None:
        """Initialize cache capacity and TTL duration in seconds."""
        self.max_entries = max(1, int(max_entries))
        self.ttl_seconds = max(0, int(ttl_seconds))
        self._store: OrderedDict[str, tuple[float, T]] = OrderedDict()
        self._lock = threading.Lock()

    def _purge_expired(self, now: float) -> None:
        """Remove all expired entries relative to the current monotonic timestamp."""
        expired_keys = [key for key, (expires_at, _) in self._store.items() if now >= expires_at]
        for key in expired_keys:
            self._store.pop(key, None)

    def get(self, key: str) -> T | None:
        """Return cached value if present and unexpired, else None."""
        now = time.monotonic()
        with self._lock:
            item = self._store.get(key)
            if item is None:
                return None
            expires_at, value = item
            if now >= expires_at:
                self._store.pop(key, None)
                return None
            self._store.move_to_end(key)
            return value

    def set(self, key: str, value: T) -> None:
        """Insert or update a cached value and evict expired or oldest entries if full."""
        now = time.monotonic()
        expires_at = now + self.ttl_seconds
        with self._lock:
            self._purge_expired(now)
            if key in self._store:
                self._store.move_to_end(key)
            self._store[key] = (expires_at, value)
            while len(self._store) > self.max_entries:
                self._store.popitem(last=False)

    def clear(self) -> None:
        """Remove all entries from the cache."""
        with self._lock:
            self._store.clear()

    def __len__(self) -> int:
        """Return the number of currently active, unexpired entries."""
        now = time.monotonic()
        with self._lock:
            self._purge_expired(now)
            return len(self._store)
