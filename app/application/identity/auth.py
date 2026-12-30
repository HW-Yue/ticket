"""仅供原三端页面本地联调。替换为正式账号服务后移除固定口令。"""

from secrets import compare_digest, token_urlsafe
from threading import RLock
from time import monotonic

from app.domain.identity.models import Actor, Organization

ACCOUNTS = {
    "guest": Actor("guest"),
    "agency": Actor("agency", Organization.AGENCY),
    "agency2": Actor("agency2", Organization.AGENCY),
    "airline": Actor("airline", Organization.AIRLINE),
}
_sessions: dict[str, tuple[Actor, float]] = {}
_lock = RLock()


def login(account: str, password: str) -> str | None:
    if account not in ACCOUNTS or not compare_digest(password.encode(), b"demo123"):
        return None
    token = token_urlsafe(32)
    with _lock:
        ts = monotonic()
        for key, (_, expiry) in list(_sessions.items()):
            if expiry <= ts:
                del _sessions[key]
        _sessions[token] = (ACCOUNTS[account], ts + 14400)
    return token


def resolve(token: str) -> Actor | None:
    with _lock:
        record = _sessions.get(token)
        if record and record[1] > monotonic():
            return record[0]
        _sessions.pop(token, None)
        return None


def logout(token: str) -> None:
    with _lock:
        _sessions.pop(token, None)
