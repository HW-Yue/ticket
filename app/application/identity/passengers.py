from collections import defaultdict
from dataclasses import replace

from app.application.identity.clock import now
from app.application.identity.ports import OrderDirectory
from app.application.shared import MissingRecord
from app.domain.access import Actor
from app.domain.identity.models import PassengerProfile
from app.domain.identity.repository import ProfileRepository
from app.domain.identity.rules import identity_of
from app.schemas.identity.contracts import ProfileCreate
from app.schemas.identity.customers import CustomerSummary, StoreCustomer
from app.schemas.identity.passengers import ProfileUpdate
from app.schemas.identity.responses import Profile, RecentTraveler
from app.schemas.shared import IdResult

ACTIVE_TRIP_STATES = {"NEW", "HELD", "ISSUED", "DISRUPTED"}


class ProfileExists(Exception):
    """同一门店已保存相同证件的档案。"""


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
        updated_at=row.updated_at or now(),
    )


def _matches(row: PassengerProfile, term: str) -> bool:
    return (
        term in row.passenger.casefold()
        or term in row.company.casefold()
        or term in row.last4.casefold()
    )


def recent(user: Actor, orders: OrderDirectory) -> list[RecentTraveler]:
    snapshots = sorted(
        orders.recent_travelers(user.account), key=lambda row: row.booking, reverse=True
    )
    seen: set[str] = set()
    result: list[RecentTraveler] = []
    for row in snapshots:
        if row.agency != user.account or row.identity_hash in seen:
            continue
        seen.add(row.identity_hash)
        result.append(
            RecentTraveler(
                id=row.booking,
                passenger=row.passenger,
                sex=row.sex,
                company=row.company,
                last4=row.last4,
            )
        )
    return result


def profiles(user: Actor, q: str, repo: ProfileRepository) -> list[Profile]:
    term = q.strip().casefold()
    rows = sorted(repo.by_agency(user.account), key=lambda row: row.id, reverse=True)
    if term:
        rows = [row for row in rows if _matches(row, term)]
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
            updated_at=now(),
        )
    )
    return IdResult(id=saved.id)


def from_order(
    key: int, user: Actor, repo: ProfileRepository, orders: OrderDirectory
) -> IdResult:
    snapshot = orders.traveler_from_order(key)
    if snapshot is None or snapshot.agency != user.account:
        raise MissingRecord("未找到该订单")
    existing = repo.by_identity(user.account, snapshot.identity_hash)
    if existing:
        return IdResult(id=existing.id)
    saved = repo.save(
        PassengerProfile(
            id=0,
            agency=user.account,
            passenger=snapshot.passenger,
            identity_hash=snapshot.identity_hash,
            last4=snapshot.last4,
            company=snapshot.company,
            sex=snapshot.sex,
            updated_at=now(),
        )
    )
    return IdResult(id=saved.id)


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
            updated_at=now(),
        )
    )
    return IdResult(id=saved.id)


def remove(key: int, user: Actor, repo: ProfileRepository) -> IdResult:
    row = _owned(repo, key, user)
    repo.delete(row.id, row.revision)
    return IdResult(id=row.id)


def summary(
    user: Actor,
    q: str,
    page: int,
    size: int,
    repo: ProfileRepository,
    orders: OrderDirectory,
) -> CustomerSummary:
    term = q.strip().casefold()
    rows = sorted(repo.by_agency(user.account), key=lambda row: row.id, reverse=True)
    if term:
        rows = [row for row in rows if _matches(row, term)]
    total = len(rows)
    start = (page - 1) * size
    trips_by_identity = defaultdict(list)
    for trip in orders.store_trips(user.account):
        trips_by_identity[trip.identity_hash].append(trip)
    customers: list[StoreCustomer] = []
    for row in rows[start : start + size]:
        trips = trips_by_identity.get(row.identity_hash, [])
        active = [trip for trip in trips if trip.state in ACTIVE_TRIP_STATES]
        destinations = list(
            dict.fromkeys(
                trip.destination
                for trip in sorted(trips, key=lambda item: item.departure)
            )
        )
        customers.append(
            StoreCustomer(
                profile_id=row.id,
                passenger=row.passenger,
                last4=row.last4,
                company=row.company,
                trips=len(trips),
                active=len(active),
                next_departure=min((trip.departure for trip in active), default=None),
                boarded=sum(1 for trip in trips if trip.boarded),
                paid=sum(trip.paid for trip in trips),
                refundable=sum(trip.refundable for trip in trips),
                destinations=destinations,
            )
        )
    return CustomerSummary(customers=customers, total=total, page=page, size=size)
