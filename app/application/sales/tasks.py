from app.application.shared import PendingUseCase
from app.domain.identity.models import Actor
from app.schemas.planning import TaskList, TaskType, Urgency


def pending(
    user: Actor, kind: TaskType | None, urgency: Urgency | None, page: int, size: int
) -> TaskList:
    raise PendingUseCase("sales.tasks.pending")
