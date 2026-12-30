from app.application.shared import PendingUseCase
from app.domain.access import Actor
from app.schemas.sales.tasks import TaskList, TaskType, Urgency


def pending(
    user: Actor, kind: TaskType | None, urgency: Urgency | None, page: int, size: int
) -> TaskList:
    raise PendingUseCase("sales.tasks.pending")
