"""Shortest Remaining Time First (preemptive SJF) scheduling."""
from __future__ import annotations

from typing import Optional, TYPE_CHECKING

from algorithms.base import BaseScheduler

if TYPE_CHECKING:
    from core.process import Process


class SRTFScheduler(BaseScheduler):
    name = "SRTF"
    preemptive = True

    def on_arrival(self, process: "Process", current_time: int) -> None:
        self.add_to_ready(process)

    def select_next(
        self,
        running: Optional["Process"],
        current_time: int,
    ) -> Optional["Process"]:
        if not self.ready_queue:
            return None
        best = min(self.ready_queue, key=lambda p: (p.remaining_time, p.arrival_time, p.pid))
        if running is None:
            return best
        if best.remaining_time < running.remaining_time:
            return best
        if best.remaining_time == running.remaining_time and best.pid < running.pid:
            return best
        return running

    def on_preempt(self, process: "Process", current_time: int) -> None:
        self.add_to_ready(process)
