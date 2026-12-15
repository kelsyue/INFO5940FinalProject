from .trip import Record, ID, City, Tag, Clock
from typing import Literal
from datetime import date
from pydantic import Field, HttpUrl


class Stamp(Record):
    url: HttpUrl
    checked: date
    status: Literal[
        "reference-link", "published-schedule", "user-provided", "estimate", "unavailable"
    ]


class Venue(Record):
    id: ID
    city: City
    name: str = Field(max_length=120)
    tags: list[Tag]
    zone: ID
    duration: int = Field(gt=0, le=480)
    fee: int | None = Field(ge=0)
    hours: tuple[Clock, Clock] | None
    source: Stamp
    lat: float | None = Field(default=None, ge=-90, le=90)
    lon: float | None = Field(default=None, ge=-180, le=180)
    estimated_duration: bool = False
