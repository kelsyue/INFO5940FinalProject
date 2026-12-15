import re
import time
from .schemas import Args, Result

NAMES = ["calendar", "providers", "transit", "attractions", "constraints", "validate"]


class Registry:
    def __init__(self, t, venues, refs, validate, until, *, request_text=""):
        # Request-local ordering only. The model must still request the tool and select an ID.
        def words(value):
            return " " + " ".join(re.findall(r"\w+", value.casefold())) + " "

        query = words(request_text)
        selected = {p.id for p in t.places}

        def priority(venue):
            name = words(venue.name).removeprefix(" the ").strip()
            match = bool(name) and f" {name} " in query
            return (not match, -len(name) if match else 0, venue.id not in selected)

        self.candidates = sorted(venues, key=priority)
        self.t = t
        self.venues = venues
        self.refs = refs
        self.validate = validate
        self.until = until
        self.calls = []
        self.outcomes = []
        self.grounded = {}
        self.names = NAMES[3:] if t.mode == "General" else NAMES[:]
        if t.city == "DC":
            self.names = [n for n in self.names if n not in ("providers", "transit")]

    def specs(self):
        return [
            dict(
                type="function",
                function=dict(
                    name=n,
                    description={"attractions": "Read up to 12 existing trip catalog places with IDs, tags, hours, fees and source. Call before proposing a place to add; use only a returned ID.", "constraints": "Read the traveler-provided trip constraints.", "validate": "Validate the existing baseline plan, not a proposed change.", "calendar": "Read calendar references.", "providers": "Read provider references.", "transit": "Read baseline transit references."}[n],
                    parameters=Args.model_json_schema(),
                ),
            )
            for n in self.names
        ]

    def call(self, name, args):
        end = min(time.monotonic() + 15, self.until)
        if len(self.calls) >= 6:
            raise TimeoutError()
        self.calls.append(name if name in self.names else "rejected")
        outcome = {"tool": name if name in self.names else "unknown", "status": "rejected"}
        self.outcomes.append(outcome)
        if name not in self.names:
            raise ValueError()
        ids = Args.model_validate(args).ids
        if set(ids) - {v.id for v in self.venues}:
            raise ValueError()
        data = {
            "calendar": lambda: self.refs["events"],
            "providers": lambda: self.refs["links"],
            "transit": lambda: self.refs["connection"],
            "constraints": lambda: self.t.model_dump(mode="json"),
            "attractions": lambda: [
                v.model_dump(mode="json") for v in self.candidates if not ids or v.id in ids
            ][:12],
            "validate": self.validate,
        }[name]()
        output = Result(data=data).model_dump_json()
        if time.monotonic() >= end or len(output) > 24000:
            outcome["status"] = "failed"
            raise TimeoutError()
        outcome["status"] = "succeeded"
        if name == "attractions":
            self.grounded.update({v["id"]: v for v in data})
        return output
