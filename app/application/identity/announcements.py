from app.application.shared import PendingUseCase
from app.domain.access import Actor
from app.schemas.identity.announcements import Announcement
from app.schemas.identity.responses import News
from app.schemas.shared import IdResult


def visible(user: Actor) -> list[News]:
    return []


def detail(key: int, user: Actor) -> News:
    raise PendingUseCase("identity.announcements.detail")


def create(data: Announcement, user: Actor) -> IdResult:
    raise PendingUseCase("identity.announcements.create")


def edit(key: int, data: Announcement, user: Actor) -> IdResult:
    raise PendingUseCase("identity.announcements.edit")


def remove(key: int, user: Actor) -> IdResult:
    raise PendingUseCase("identity.announcements.remove")
