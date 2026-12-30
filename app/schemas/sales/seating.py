from pydantic import (
    Field,
    PositiveInt,
)

from app.schemas.shared import Form


class SeatChoice(Form):
    position_no: PositiveInt = Field(le=1000, description="选座图中的座位序号")
    previous: int = Field(
        ge=0, le=1000, description="当前座位序号，未选填 0，防止旧页面覆盖"
    )


class Seat(Form):
    position_no: PositiveInt
    label: str
    occupied: bool
    mine: bool
    window: bool


class SeatMap(Form):
    flight: PositiveInt
    booking: PositiveInt
    registration: str
    model: str
    selected: int
    seats: list[Seat]
