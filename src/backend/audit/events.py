import json, uuid
from datetime import datetime, timezone
from backend.runtime.settings import ROOT

fields = json.loads((ROOT / "config/contracts/safe-event.schema.json").read_text())["properties"]


def event(code, outcome):
    if code not in fields["code"]["enum"] or outcome not in fields["outcome"]["enum"]:
        raise ValueError("Invalid event")
    return dict(
        code=code,
        outcome=outcome,
        time=datetime.now(timezone.utc).isoformat(),
        severity="warning" if outcome in ("denied", "failed") else "info",
        id=uuid.uuid4().hex,
    )
