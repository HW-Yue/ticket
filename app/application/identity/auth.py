"""账号认证与会话。演示账号口令仍为 demo123，但只保存口令摘要。"""

from secrets import token_urlsafe
from threading import RLock
from time import monotonic

from app.domain.access import Actor, Organization
from app.domain.identity.models import Account
from app.domain.identity.repository import AccountRepository
from app.domain.identity.rules import hash_password, verify_password
from app.repositories.identity.memory import Accounts

ACCOUNTS = {
    "guest": Actor("guest"),
    "agency": Actor("agency", Organization.AGENCY),
    "agency2": Actor("agency2", Organization.AGENCY),
    "airline": Actor("airline", Organization.AIRLINE),
}
SESSION_TTL = 14400


class AuthService:
    def __init__(
        self,
        accounts: AccountRepository,
        *,
        clock=monotonic,
        ttl: float = SESSION_TTL,
    ):
        self.accounts = accounts
        self.clock = clock
        self.ttl = ttl
        self._sessions: dict[str, tuple[str, float]] = {}
        self._lock = RLock()

    def login(self, account: str, password: str) -> str | None:
        row = self.accounts.by_username(account)
        if (
            not row
            or not row.enabled
            or not verify_password(password, row.password_hash)
        ):
            return None
        token = token_urlsafe(32)
        with self._lock:
            self._purge()
            self._sessions[token] = (row.username, self.clock() + self.ttl)
        return token

    def resolve(self, token: str) -> Actor | None:
        with self._lock:
            record = self._sessions.get(token)
            if not record or record[1] <= self.clock():
                self._sessions.pop(token, None)
                return None
            username = record[0]
        row = self.accounts.by_username(username)
        if not row or not row.enabled:
            return None
        return Actor(row.username, row.organization)

    def logout(self, token: str) -> None:
        with self._lock:
            self._sessions.pop(token, None)

    def _purge(self) -> None:
        current = self.clock()
        for key, (_, expiry) in list(self._sessions.items()):
            if expiry <= current:
                del self._sessions[key]


def _seed() -> Accounts:
    repo = Accounts()
    for name, actor in ACCOUNTS.items():
        repo.save(
            Account(
                id=0,
                username=name,
                agency=name if actor.organization == Organization.AGENCY else None,
                organization=actor.organization,
                password_hash=hash_password("demo123"),
            )
        )
    return repo


_service = AuthService(_seed())


def login(account: str, password: str) -> str | None:
    return _service.login(account, password)


def resolve(token: str) -> Actor | None:
    return _service.resolve(token)


def logout(token: str) -> None:
    _service.logout(token)
