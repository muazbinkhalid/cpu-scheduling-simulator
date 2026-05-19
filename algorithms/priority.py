"""Priority scheduling (preemptive and non-preemptive)."""
from __future__ import annotations

from typing import Optional, TYPE_CHECKING

from algorithms.base import BaseScheduler

if TYPE_CHECKING:
    from core.process import Process


class PriorityScheduler(BaseScheduler):
    """Lower priority number = higher priority."""

    def __init__(self, preemptive: bool = False, time_quantum: int = 2) -> None:
        super().__init__(time_quantum)
        self.preemptive = preemptive
        self.name = "Priority Preemptive" if preemptive else "Priority Non-Preemptive"

    def _key(self, p: "Process") -> tuple:
        return (p.priority, p.arrival_time, p.pid)

    def on_arrival(self, process: "Process", current_time: int) -> None:
        self.add_to_ready(process)

    def select_next(
        self,
        running: Optional["Process"],
        current_time: int,
    ) -> Optional["Process"]:
        if not self.ready_queue:
            return running
        best = min(self.ready_queue, key=self._key)
        if running is None:
            return best
        if not self.preemptive:
            return running
        if self._key(best) < self._key(running):
            return best
        return running

    def on_preempt(self, process: "Process", current_time: int) -> None:
        self.add_to_ready(process)
