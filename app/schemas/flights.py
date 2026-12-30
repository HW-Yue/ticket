from datetime import date, timedelta
from typing import Annotated, Self

from pydantic import Field, NaiveDatetime, model_validator

from app.schemas.forms import Form


class Adjustment(Form):
    price: int = Field(gt=0, le=100000)
    capacity: int = Field(gt=0, le=1000)


class FlightBase(Adjustment):
    code: str = Field(pattern=r"^[A-Z0-9]{2,12}$")
    origin: str = Field(min_length=1, max_length=30)
    destination: str = Field(min_length=1, max_length=30)

    @model_validator(mode="after")
    def different_cities(self) -> Self:
        if self.origin.casefold() == self.destination.casefold():
            raise ValueError("起降城市不能相同")
        return self


class Flight(FlightBase):
    departure: NaiveDatetime
    arrival: NaiveDatetime | None = None

    @model_validator(mode="after")
    def valid_times(self) -> Self:
        if self.arrival and not timedelta(
            0
        ) < self.arrival - self.departure <= timedelta(days=1):
            raise ValueError("到达时间须晚于起飞时间，且航程不能超过 24 小时")
        return self


class RoutePlan(FlightBase):
    takeoff: str = Field(pattern=r"^([01][0-9]|2[0-3]):[0-5][0-9]$")
    duration: int = Field(ge=1, le=1440)
    enabled: bool = True


class Schedule(Form):
    start: date
    end: date
    weekdays: set[Annotated[int, Field(ge=1, le=7)]] = Field(min_length=1)


class Cancellation(Form):
    affected: dict[int, str] | None = None
