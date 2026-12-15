from collections import deque
import time


class Alerts:
    def __init__(self):
        self.denied = deque(maxlen=5)
        self.flags = set()
        self.failures = 0

    def record(self, code, outcome):
        if outcome == "denied":
            self.denied.append(time.monotonic())
            if len(self.denied) == 5 and self.denied[-1] - self.denied[0] <= 300:
                self.flags.add("Repeated access denials")
        if outcome == "failed" and code in ("restore", "backup", "integrity"):
            self.flags.add(code + " failed")
        if code == "job":
            if outcome == "failed":
                self.failures += 1
            if outcome == "ok":
                self.failures = 0
            if self.failures >= 3:
                self.flags.add("Repeated planning failures")
