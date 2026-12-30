from typing import Literal

from pydantic import (
    Field,
)

from app.schemas.shared import Form


class Announcement(Form):
    title: str = Field(min_length=1, max_length=80)
    body: str = Field(min_length=1, max_length=2000)
    audience: Literal["all", "guest", "agency"]
    published: bool = False
