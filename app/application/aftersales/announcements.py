from app.application.shared import PendingUseCase
from app.domain.identity.models import Actor
from app.schemas.announcements import Announcement
from app.schemas.operations import IdResult
from app.schemas.responses import News


def visible(user: Actor) -> list[News]:
    return []


def detail(key: int, user: Actor) -> News:
    raise PendingUseCase("aftersales.announcements.detail")


def create(data: Announcement, user: Actor) -> IdResult:
    raise PendingUseCase("aftersales.announcements.create")


def edit(key: int, data: Announcement, user: Actor) -> IdResult:
    raise PendingUseCase("aftersales.announcements.edit")


def remove(key: int, user: Actor) -> IdResult:
    raise PendingUseCase("aftersales.announcements.remove")
