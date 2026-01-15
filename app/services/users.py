from __future__ import annotations

from dataclasses import dataclass
from threading import Lock

from app.core.security import get_password_hash, verify_password


@dataclass
class _UserRecord:
    username: str
    email: str
    hashed_password: str


class UserService:
    def __init__(self) -> None:
        self._lock = Lock()
        self._users_by_username: dict[str, _UserRecord] = {}

    def reset(self) -> None:
        with self._lock:
            self._users_by_username = {}

    def register(self, username: str, email: str, password: str) -> _UserRecord | None:
        username_key = username.lower()
        with self._lock:
            if username_key in self._users_by_username:
                return None
            rec = _UserRecord(username=username, email=email, hashed_password=get_password_hash(password))
            self._users_by_username[username_key] = rec
            return rec

    def authenticate(self, username: str, password: str) -> _UserRecord | None:
        username_key = username.lower()
        with self._lock:
            rec = self._users_by_username.get(username_key)
        if rec is None:
            return None
        if not verify_password(password, rec.hashed_password):
            return None
        return rec

    def get_by_username(self, username: str) -> _UserRecord | None:
        with self._lock:
            return self._users_by_username.get(username.lower())


user_service = UserService()
