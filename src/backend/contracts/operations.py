from .trip import Record, Trip, ID
from pydantic import Field


class Generate(Record):
    trip: Trip
    text: str = Field(default="", max_length=2000)
    structured: bool = False


class Revision(Record):
    version: int = Field(ge=1)
    day: int = Field(ge=1, le=5)
    text: str = Field(default="", max_length=2000)
    target: int | None = Field(default=None, ge=0, le=30000)
    cheaper: bool = False
    count: int | None = Field(default=None, ge=1, le=6)
    drop: bool = False
    protected: list[ID] = Field(default_factory=list, max_length=4)
    add: ID | None = None
    fill: bool = False
    broader: bool = False
    proposal: ID | None = None
    expanded: Trip | None = None


class Save(Record):
    job: ID
    accept_partial: bool = False
    confirm: ID


class Reset(Record):
    confirmation: ID
