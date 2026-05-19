"""First Come First Served scheduling."""
from __future__ import annotations

from typing import Optional, TYPE_CHECKING

from algorithms.base import BaseScheduler

if TYPE_CHECKING:
    from core.process import Process


class FCFSScheduler(BaseScheduler):
    name = "FCFS"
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
        self.ready_queue.sort(key=lambda p: (p.arrival_time, p.pid))
        return self.ready_queue[0]

    def on_preempt(self, process: "Process", current_time: int) -> None:
        pass
