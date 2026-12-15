from backend.audit.append import Audit
from backend.readiness.status import status


def test_alerts():
    a = Audit()
    for _ in range(5):
        a.alerts.record("login", "denied")
    for _ in range(3):
        a.alerts.record("job", "failed")
    assert len(status(a, False, False, "unknown", 0)["alerts"]) == 2
