from __future__ import annotations

from collections import deque


class KillSwitch:
    def __init__(self, max_consecutive_errors: int = 3):
        self.max_consecutive_errors = max_consecutive_errors
        self._errors: deque[str] = deque(maxlen=max_consecutive_errors)

    def note_error(self, reason: str) -> None:
        self._errors.append(reason)

    def clear(self) -> None:
        self._errors.clear()

    def triggered(self) -> bool:
        return len(self._errors) >= self.max_consecutive_errors

    def reasons(self) -> list[str]:
        return list(self._errors)
