from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, PositiveInt


class Form(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class IdResult(Form):
    id: PositiveInt


class Movement(BaseModel):
    id: PositiveInt
    booking: PositiveInt
    kind: str
    amount: int = Field(description="正数为收款，负数为退款，零表示无差额")
    created: datetime


MessageState = Literal[
    "NEW",
    "HELD",
    "ISSUED",
    "BOARDED",
    "CLOSED",
    "EXPIRED",
    "REFUND_DUE",
    "REFUNDED",
    "DISRUPTED",
    "CHANGED",
]
