"""Simulation event logger."""
from __future__ import annotations

from datetime import datetime
from typing import List


class SimulationLogger:
    def __init__(self, max_entries: int = 500) -> None:
        self.max_entries = max_entries
        self.entries: List[str] = []

    def log(self, message: str) -> str:
        ts = datetime.now().strftime("%H:%M:%S")
        entry = f"[{ts}] {message}"
        self.entries.append(entry)
        if len(self.entries) > self.max_entries:
            self.entries = self.entries[-self.max_entries :]
        return entry

    def clear(self) -> None:
        self.entries.clear()

    def get_text(self) -> str:
        return "\n".join(self.entries)
