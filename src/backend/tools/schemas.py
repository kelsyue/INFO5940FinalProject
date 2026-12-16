from typing import Literal
from backend.contracts.trip import Record, ID, Trip, Tag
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


class PreferenceProposal(Record):
    pace: Literal["Relaxed", "Balanced", "Packed"] | None = Field(description="Requested trip pace, or null when not requested.")
    interests: list[Tag] | None = Field(min_length=1, max_length=4, description="Requested interests, or null when not requested.")
    ranking: Literal["Interests", "Travel"] | None = Field(description="Requested ranking priority, or null when not requested.")
