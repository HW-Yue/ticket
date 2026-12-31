from dataclasses import replace
from datetime import datetime, timedelta, timezone

from app.application.shared import MissingRecord, PendingUseCase
from app.domain.access import Actor
from app.domain.identity.models import PassengerProfile
from app.domain.identity.repository import ProfileRepository
from app.domain.identity.rules import identity_of
from app.schemas.identity.contracts import ProfileCreate
from app.schemas.identity.passengers import ProfileUpdate
from app.schemas.identity.responses import Profile, RecentTraveler
from app.schemas.shared import IdResult


class ProfileExists(Exception):
    """同一门店已保存相同证件的档案。"""


def _now() -> datetime:
    return datetime.now(timezone(timedelta(hours=8))).replace(
        tzinfo=None, microsecond=0
    )


def _owned(repo: ProfileRepository, key: int, user: Actor) -> PassengerProfile:
    row = repo.get(key)
    if row is None or row.agency != user.account:
        raise MissingRecord("未找到该旅客档案")
    return row


def _view(row: PassengerProfile) -> Profile:
    return Profile(
        id=row.id,
        passenger=row.passenger,
        sex=row.sex,
        company=row.company,
        last4=row.last4,
        updated_at=row.updated_at or _now(),
    )


def recent(user: Actor) -> list[RecentTraveler]:
    return []


def profiles(user: Actor, q: str, repo: ProfileRepository) -> list[Profile]:
    term = q.strip().casefold()
    rows = sorted(repo.by_agency(user.account), key=lambda row: row.id, reverse=True)
    if term:
        rows = [
            row
            for row in rows
            if term in row.passenger.casefold()
            or term in row.company.casefold()
            or term in row.last4.casefold()
        ]
    return [_view(row) for row in rows]


def create(data: ProfileCreate, user: Actor, repo: ProfileRepository) -> IdResult:
    digest, last4 = identity_of(data.number)
    if repo.by_identity(user.account, digest):
        raise ProfileExists("本店已保存该证件的旅客档案")
    saved = repo.save(
        PassengerProfile(
            id=0,
            agency=user.account,
            passenger=data.passenger,
            identity_hash=digest,
            last4=last4,
            company=data.company,
            sex=data.sex,
            updated_at=_now(),
        )
    )
    return IdResult(id=saved.id)


def from_order(key: int, user: Actor) -> IdResult:
    raise PendingUseCase("identity.passengers.from_order")


def detail(key: int, user: Actor, repo: ProfileRepository) -> Profile:
    return _view(_owned(repo, key, user))


def edit(
    key: int, data: ProfileUpdate, user: Actor, repo: ProfileRepository
) -> IdResult:
    row = _owned(repo, key, user)
    digest, last4 = row.identity_hash, row.last4
    if data.number is not None:
        digest, last4 = identity_of(data.number)
        other = repo.by_identity(user.account, digest)
        if other and other.id != row.id:
            raise ProfileExists("本店已保存该证件的旅客档案")
    saved = repo.save(
        replace(
            row,
            passenger=data.passenger,
            sex=data.sex,
            company=data.company,
            identity_hash=digest,
            last4=last4,
            updated_at=_now(),
        )
    )
    return IdResult(id=saved.id)


def remove(key: int, user: Actor, repo: ProfileRepository) -> IdResult:
    row = _owned(repo, key, user)
    repo.delete(row.id, row.revision)
    return IdResult(id=row.id)
