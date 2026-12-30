from datetime import datetime
from typing import Self

from pydantic import (
    Field,
    PositiveInt,
    model_validator,
)

from app.schemas.shared import Form


class Dispatch(Form):
    plane: PositiveInt
    source_id: PositiveInt = Field(description="出发机场编号")
    target_id: PositiveInt = Field(description="到达机场编号")
    gate: str = Field(pattern=r"^[A-Z0-9-]{1,12}$", description="登机口")

    @model_validator(mode="after")
    def distinct(self) -> Self:
        if self.source_id == self.target_id:
            raise ValueError("起降机场不能相同")
        return self


class DispatchInfo(Dispatch):
    flight: PositiveInt
    starts: datetime
    ends: datetime
    registration: str
    model: str
    origin_airport: str
    destination_airport: str
    departure_terminal: str
    arrival_terminal: str
    code: str
    departure: datetime
    arrival: datetime
    status: str
