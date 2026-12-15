from typing import Protocol


class Events(Protocol):
    def emit(self, code: str, outcome: str) -> None: ...


class Model(Protocol):
    def infer(self, messages: list, tools: list, remaining: float) -> dict: ...
