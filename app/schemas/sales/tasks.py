from datetime import datetime
from typing import Literal

from pydantic import BaseModel

TaskType = Literal["PAY", "PICKUP", "REFUND", "REBOOK", "BOARD"]

Urgency = Literal["OVERDUE", "TODAY", "UPCOMING", "ACTION"]


class Task(BaseModel):
    booking: int
    flight: int
    passenger: str
    code: str
    origin: str
    destination: str
    departure: datetime
    action: TaskType
    urgency: Urgency
    due_at: datetime | None
    opens_at: datetime | None
    amount: int
    can_handle: bool


class TaskList(BaseModel):
    generated: datetime
    items: list[Task]
    total: int
    overdue: int
    due_today: int
    by_action: dict[TaskType, int]
    page: int
    size: int
