"""Round Robin scheduling."""
from __future__ import annotations

from collections import deque
from typing import Deque, Optional, TYPE_CHECKING

from algorithms.base import BaseScheduler

if TYPE_CHECKING:
    from core.process import Process


class RoundRobinScheduler(BaseScheduler):
    name = "Round Robin"
    preemptive = True
    uses_quantum = True

    def __init__(self, time_quantum: int = 2) -> None:
        self.time_quantum = time_quantum
        self.current_quantum_used = 0
        self._queue: Deque["Process"] = deque()

    def reset(self) -> None:
        self._queue.clear()
        self.current_quantum_used = 0

    @property
    def ready_queue(self):
        return list(self._queue)

    @ready_queue.setter
    def ready_queue(self, value):
        self._queue = deque(value)

    def add_to_ready(self, process: "Process") -> None:
        if process not in self._queue:
            self._queue.append(process)

    def remove_from_ready(self, process: "Process") -> None:
        try:
            self._queue.remove(process)
        except ValueError:
            pass

    def on_arrival(self, process: "Process", current_time: int) -> None:
        self.add_to_ready(process)

    def _expired(self, running: "Process") -> bool:
        return running.quantum_used >= self.time_quantum

    def select_next(
        self,
        running: Optional["Process"],
        current_time: int,
    ) -> Optional["Process"]:
        if running is not None and not self._expired(running):
            return running
        if not self._queue:
            return None
        return self._queue[0]

    def on_preempt(self, process: "Process", current_time: int) -> None:
        process.quantum_used = 0
        self.current_quantum_used = 0
        self.add_to_ready(process)

    def on_complete(self, process: "Process", current_time: int) -> None:
        self.remove_from_ready(process)
        process.quantum_used = 0
        self.current_quantum_used = 0
