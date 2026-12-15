from backend.contracts.trip import Record, ID, Trip
from pydantic import Field


class Args(Record):
    ids: list[ID] = Field(default_factory=list, max_length=12)


class Result(Record):
    data: list | dict | str


class Proposal(Record):
    trip: Trip
    add: ID | None = None
    target: int | None = Field(default=None, ge=0, le=30000)
    cheaper: bool = False
    fill: bool = False
    count: int | None = Field(default=None, ge=1, le=6)


class PlaceChoice(Record):
    add: ID | None = None
