from datetime import date, datetime, timedelta
from typing import Literal, Annotated
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False, str_strip_whitespace=True)


ID = Annotated[str, Field(pattern=r"^[a-zA-Z0-9_-]{1,128}$")]
Clock = Annotated[str, Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")]
Tag = Literal["art", "history", "nature", "food", "architecture", "shopping", "pop culture"]
City = ID


class OnlinePlace(Record):
    id: ID
    name: str = Field(min_length=1, max_length=120)
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    category: str = Field(default="", max_length=80)
    opening_hours_info: str | None = Field(default=None, max_length=300)
    admission_info: str | None = Field(default=None, max_length=300)
    duration: int = Field(default=60, ge=15, le=480)
    checked: date = Field(default_factory=date.today)

    @model_validator(mode="after")
    def osm_id(self):
        import re
        if not re.fullmatch(r"osm_(?:N|W|R|node|way|relation)_[0-9]+", self.id):
            raise ValueError("Invalid OpenStreetMap ID")
        return self


class Trip(Record):
    mode: Literal["General", "Cornell"] = "General"
    campus: Literal["North", "West", "Central"] | None = None
    city: City
    destination_name: str | None = Field(default=None, min_length=1, max_length=160)
    destination_lat: float | None = Field(default=None, ge=-90, le=90)
    destination_lon: float | None = Field(default=None, ge=-180, le=180)
    timezone: str = Field(default="America/New_York", max_length=80)
    places: list[OnlinePlace] = Field(default_factory=list, max_length=24)
    travel_origin: str | None = Field(default=None, max_length=160)
    travel_date: date | None = None
    travel_earliest: Clock | None = None
    return_date: date | None = None
    return_earliest: Clock | None = None
    arrival_instant: AwareDatetime | None = None
    departure_instant: AwareDatetime | None = None
    arrival_source: Literal["Trip Topology"] | None = None
    departure_source: Literal["Trip Topology"] | None = None
    start: date
    days: int = Field(ge=1, le=5, strict=True)
    adults: int = Field(default=1, ge=1, le=4, strict=True)
    budget: int = Field(default=7500, ge=2500, le=30000, strict=True)
    food: int = Field(default=2500, ge=0, strict=True)
    food_suggestions: bool = False
    requested_meal_days: dict[ID, date] = Field(default_factory=dict, max_length=5)
    interests: list[Tag] = Field(min_length=1, max_length=4)
    pace: Literal["Relaxed", "Balanced", "Packed"] = "Balanced"
    ranking: Literal["Interests", "Travel"] = "Interests"
    fuller_day: bool = False
    meal_break_minutes: int = Field(default=45, ge=0, le=120)
    must: list[ID] = Field(default_factory=list, max_length=24)
    avoid: list[ID] = Field(default_factory=list, max_length=24)
    first: tuple[Clock, Clock] | None = None
    last: tuple[Clock, Clock] | None = None
    arrival: Clock | None = None
    departure: Clock | None = None
    after: int = Field(default=60, ge=60, le=1440)
    before: int = Field(default=90, ge=90, le=1440)
    margin: int = Field(default=15, ge=15, le=1440)
    terminal: ID | None = None
    board: Clock | None = None
    confirmed: dict[ID, tuple[date, Clock, Clock]] = Field(default_factory=dict, max_length=24)

    @model_validator(mode="after")
    def validate_trip(self):
        try:
            ZoneInfo(self.timezone)
        except (ZoneInfoNotFoundError, ValueError):
            raise ValueError("Select a valid time zone")
        if self.city not in ("NYC", "DC") and (not self.destination_name or self.destination_lat is None or self.destination_lon is None):
            raise ValueError("Select a destination")
        if len({p.id for p in self.places}) != len(self.places):
            raise ValueError("Duplicate online place")
        if not set(self.requested_meal_days) <= ({p.id for p in self.places} & set(self.must)):
            raise ValueError("Meal must be a selected place")
        if any(not 0 <= (day - self.start).days < self.days for day in self.requested_meal_days.values()):
            raise ValueError("Meal date must fall within the trip")
        if self.return_date and self.travel_date and self.return_date < self.travel_date:
            raise ValueError("Return travel date is before outbound date")
        if self.travel_date and self.travel_date > self.start + timedelta(days=self.days - 1):
            raise ValueError("Outbound travel is after the itinerary")
        if self.return_date and self.return_date < self.start:
            raise ValueError("Return travel is before the itinerary")
        if self.arrival_instant and self.departure_instant and self.arrival_instant >= self.departure_instant:
            raise ValueError("Confirmed arrival must precede departure")
        if bool(self.arrival_instant) != bool(self.arrival_source) or bool(self.departure_instant) != bool(self.departure_source):
            raise ValueError("Confirmed travel anchor needs source")
        if 0 < self.meal_break_minutes < 15:
            raise ValueError("Meal break must be zero or at least 15 minutes")
        if self.food > self.budget:
            raise ValueError("Food exceeds budget")
        if self.mode == "Cornell" and not self.campus:
            raise ValueError("Select a campus")
        if self.mode == "General" and (self.campus or self.board or self.terminal):
            raise ValueError("Clear campus fields")
        if self.city != "NYC" and (self.board or self.terminal):
            raise ValueError("NYC corridor only")
        if self.start.year > 9998 or self.start.year < 1900:
            raise ValueError("Invalid year")
        for seq in (self.interests, self.must, self.avoid):
            if len(set(seq)) != len(seq):
                raise ValueError("Duplicate selection")
        if set(self.must) & set(self.avoid):
            raise ValueError("Conflicting visits")
        for w in [self.first, self.last, *[x[1:] for x in self.confirmed.values()]]:
            if w and w[0] >= w[1]:
                raise ValueError("End must follow start")
        return self
