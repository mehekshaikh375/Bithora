import threading
import time


class TTLCache:
    """Tiny thread-safe in-memory cache with per-key expiry."""

    def __init__(self):
        self._data: dict = {}
        self._lock = threading.Lock()

    def get(self, key):
        """Return the value if it has not expired, else None."""
        with self._lock:
            item = self._data.get(key)
            if item and item[1] > time.monotonic():
                return item[0]
            return None

    def set(self, key, value, ttl: float) -> None:
        with self._lock:
            self._data[key] = (value, time.monotonic() + ttl)

    def delete(self, key) -> None:
        with self._lock:
            self._data.pop(key, None)

    def clear(self) -> None:
        with self._lock:
            self._data.clear()


cache = TTLCache()
