from .trip import Record, Trip, ID
from pydantic import Field, field_validator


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
    protected: list[ID] = Field(default_factory=list, max_length=6)
    add: ID | None = None
    order: list[ID] | None = Field(default=None, min_length=1, max_length=6)
    fill: bool = False
    broader: bool = False
    proposal: ID | None = None
    expanded: Trip | None = None

    @field_validator("protected")
    @classmethod
    def distinct_stops(cls, values):
        if len(values) != len(set(values)):
            raise ValueError("Select each protected stop only once")
        return values

    @field_validator("order")
    @classmethod
    def distinct_order(cls, values):
        if values is not None and len(values) != len(set(values)):
            raise ValueError("Select each stop only once")
        return values


class Save(Record):
    job: ID
    accept_partial: bool = False
    confirm: ID


class DraftRevision(Revision):
    confirm: ID


class Reset(Record):
    confirmation: ID
