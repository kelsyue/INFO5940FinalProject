from .trip import Record, Trip
from .evidence import Venue


class Visit(Record):
    venue: Venue
    start: int
    end: int
    travel: int
    evidence: str


class Day(Record):
    date: str
    visits: list[Visit]
    known: int
    group: int
    complete: bool
    issues: list[str]
    coverage_version: int = 0
    activity_window: tuple[int, int] | None = None
    meal_break: tuple[int, int] | None = None
    gaps: list[tuple[int, int]] = []
    search_limited: bool = False


class Draft(Record):
    trip: Trip
    days: list[Day]
    issues: list[str]
    historical: bool
    evidence: dict
    version: str
