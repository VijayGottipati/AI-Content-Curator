from datetime import datetime, timedelta
from threading import Lock
from typing import Any, Dict, Optional


class InMemoryCache:
    def __init__(self) -> None:
        self._store: Dict[str, tuple[Any, datetime]] = {}
        self._lock = Lock()

    def set(self, key: str, value: Any, ttl_seconds: int = 300) -> None:
        with self._lock:
            self._store[key] = (value, datetime.utcnow() + timedelta(seconds=ttl_seconds))

    def get(self, key: str) -> Optional[Any]:
        with self._lock:
            if key not in self._store:
                return None
            value, expiry = self._store[key]
            if datetime.utcnow() > expiry:
                self._store.pop(key, None)
                return None
            return value

    def delete(self, key: str) -> None:
        with self._lock:
            self._store.pop(key, None)
