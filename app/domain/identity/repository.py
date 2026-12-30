from typing import Protocol

from app.domain.shared import Repository

from .models import Account, PassengerProfile


class ProfileRepository(Repository[PassengerProfile], Protocol):
    def by_agency(self, agency: str) -> list[PassengerProfile]: ...


class AccountRepository(Repository[Account], Protocol):
    def by_username(self, username: str) -> Account | None: ...
