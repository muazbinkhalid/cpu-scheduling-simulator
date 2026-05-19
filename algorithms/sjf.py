"""Shortest Job First (non-preemptive) scheduling."""
from __future__ import annotations

from typing import Optional, TYPE_CHECKING

from algorithms.base import BaseScheduler

if TYPE_CHECKING:
    from core.process import Process


class SJFScheduler(BaseScheduler):
    name = "SJF Non-Preemptive"
    preemptive = False

    def on_arrival(self, process: "Process", current_time: int) -> None:
        self.add_to_ready(process)

    def select_next(
        self,
        running: Optional["Process"],
        current_time: int,
    ) -> Optional["Process"]:
        if running is not None:
            return running
        if not self.ready_queue:
            return None
        return min(self.ready_queue, key=lambda p: (p.remaining_time, p.arrival_time, p.pid))

    def on_preempt(self, process: "Process", current_time: int) -> None:
        pass
