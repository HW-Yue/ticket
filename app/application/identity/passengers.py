from app.application.shared import PendingUseCase
from app.domain.identity.models import Actor
from app.schemas.operations import IdResult
from app.schemas.passengers import ProfileCreate, ProfileUpdate
from app.schemas.responses import Profile, RecentTraveler


def recent(user: Actor) -> list[RecentTraveler]:
    return []


def profiles(user: Actor, q: str) -> list[Profile]:
    return []


def create(data: ProfileCreate, user: Actor) -> IdResult:
    raise PendingUseCase("identity.passengers.create")


def from_order(key: int, user: Actor) -> IdResult:
    raise PendingUseCase("identity.passengers.from_order")


def detail(key: int, user: Actor) -> Profile:
    raise PendingUseCase("identity.passengers.detail")


def edit(key: int, data: ProfileUpdate, user: Actor) -> IdResult:
    raise PendingUseCase("identity.passengers.edit")


def remove(key: int, user: Actor) -> IdResult:
    raise PendingUseCase("identity.passengers.remove")
