from typing import Literal

from pydantic import (
    Field,
)

from app.schemas.shared import Form


class Passenger(Form):
    passenger: str = Field(min_length=1, max_length=40)
    sex: Literal["男", "女"]
    company: str = Field(default="", max_length=80)


class ProfileCreate(Passenger):
    number: str
