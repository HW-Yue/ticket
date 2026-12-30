from datetime import datetime
from typing import Self

from pydantic import (
    Field,
    NaiveDatetime,
    PositiveInt,
    model_validator,
)

from app.schemas.shared import Form


class Airport(Form):
    code: str = Field(pattern=r"^[A-Z]{3}$", description="机场三字码")
    name: str = Field(min_length=2, max_length=60, description="机场全称")
    city: str = Field(min_length=1, max_length=30, description="与班次起降城市一致")
    terminal: str = Field(min_length=1, max_length=20, description="默认航站楼")
    connection_minutes: int = Field(ge=15, le=720, description="同机场最短转机分钟数")
    enabled: bool = True


class AirportInfo(Airport):
    id: PositiveInt
    revision: PositiveInt


class Aircraft(Form):
    registration: str = Field(
        pattern=r"^[A-Z0-9][A-Z0-9-]{2,11}$", description="机身注册号"
    )
    model: str = Field(min_length=1, max_length=40, description="机型")
    seat_count: int = Field(ge=1, le=1000, description="物理座位数")
    columns_per_row: int = Field(ge=1, le=10, description="单排座位数，跳过字母 I")
    turnaround: int = Field(ge=0, le=360, description="到达后预留的地面周转分钟数")
    enabled: bool = True


class PlaneInfo(Aircraft):
    id: PositiveInt
    revision: PositiveInt


class Maintenance(Form):
    starts: NaiveDatetime
    ends: NaiveDatetime
    reason: str = Field(min_length=2, max_length=200)

    @model_validator(mode="after")
    def valid_range(self) -> Self:
        if self.ends <= self.starts:
            raise ValueError("维护结束时间须晚于开始时间")
        return self


class MaintenanceInfo(Maintenance):
    id: PositiveInt
    plane: PositiveInt


class Availability(PlaneInfo):
    available: bool
    reason: str | None
    reserved_until: datetime
