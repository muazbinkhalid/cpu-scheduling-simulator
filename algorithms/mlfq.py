"""Multilevel Feedback Queue scheduling with aging."""
from __future__ import annotations

from collections import deque
from typing import Deque, List, Optional, TYPE_CHECKING

from algorithms.base import BaseScheduler

if TYPE_CHECKING:
    from core.process import Process


class MLFQScheduler(BaseScheduler):
    name = "MLFQ"
    preemptive = True
    uses_quantum = True

    def __init__(
        self,
        time_quantum: int = 2,
        num_queues: int = 3,
        quantums: Optional[List[int]] = None,
        aging_interval: int = 5,
    ) -> None:
        super().__init__(time_quantum)
        self.num_queues = max(1, num_queues)
        self.quantums = quantums or [2 ** i for i in range(self.num_queues)]
        while len(self.quantums) < self.num_queues:
            self.quantums.append(self.quantums[-1] * 2)
        self.quantums = self.quantums[: self.num_queues]
        self.aging_interval = aging_interval
        self.queues: List[Deque["Process"]] = [deque() for _ in range(self.num_queues)]
        self._ticks_since_aging = 0

    def reset(self) -> None:
        super().reset()
        self.queues = [deque() for _ in range(self.num_queues)]
        self._ticks_since_aging = 0

    @property
    def ready_queue(self) -> List["Process"]:
        result = []
        for q in self.queues:
            result.extend(list(q))
        return result

    @ready_queue.setter
    def ready_queue(self, value) -> None:
        pass

    def configure(
        self,
        num_queues: int,
        quantums: List[int],
        aging_interval: int,
    ) -> None:
        self.num_queues = max(1, num_queues)
        self.quantums = quantums[: self.num_queues]
        while len(self.quantums) < self.num_queues:
            self.quantums.append(self.quantums[-1] * 2 if self.quantums else 2)
        self.aging_interval = aging_interval
        old = self.ready_queue
        self.queues = [deque() for _ in range(self.num_queues)]
        for p in old:
            p.mlfq_level = min(p.mlfq_level, self.num_queues - 1)
            self.queues[p.mlfq_level].append(p)

    def add_to_ready(self, process: "Process") -> None:
        level = min(process.mlfq_level, self.num_queues - 1)
        q = self.queues[level]
        if process not in q:
            q.append(process)

    def remove_from_ready(self, process: "Process") -> None:
        level = min(process.mlfq_level, self.num_queues - 1)
        q = self.queues[level]
        try:
            q.remove(process)
        except ValueError:
            for dq in self.queues:
                try:
                    dq.remove(process)
                    return
                except ValueError:
                    continue

    def on_arrival(self, process: "Process", current_time: int) -> None:
        process.mlfq_level = 0
        process.quantum_used = 0
        self.add_to_ready(process)

    def _get_quantum(self, process: "Process") -> int:
        level = min(process.mlfq_level, self.num_queues - 1)
        return self.quantums[level]

    def select_next(
        self,
        running: Optional["Process"],
        current_time: int,
    ) -> Optional["Process"]:
        if running is not None:
            q_limit = self._get_quantum(running)
            if running.quantum_used < q_limit:
                return running

        for level, q in enumerate(self.queues):
            if q:
                return q[0]
        return None

    def on_quantum_expired(self, process: "Process") -> None:
        """Demote process after quantum expires (called by simulation engine)."""
        self._demote(process)

    def _demote(self, process: "Process") -> None:
        self.remove_from_ready(process)
        if process.mlfq_level < self.num_queues - 1:
            process.mlfq_level += 1
        process.quantum_used = 0
        self.add_to_ready(process)

    def on_preempt(self, process: "Process", current_time: int) -> None:
        self.add_to_ready(process)

    def on_tick_end(self, running: Optional["Process"], current_time: int) -> None:
        self._ticks_since_aging += 1
        if self._ticks_since_aging >= self.aging_interval:
            self._apply_aging()
            self._ticks_since_aging = 0

    def _apply_aging(self) -> None:
        """Promote processes that have waited too long (starvation prevention)."""
        for level in range(self.num_queues - 1, 0, -1):
            q = self.queues[level]
            promoted = []
            for p in list(q):
                if p.total_wait_accumulated >= self.aging_interval * (level + 1):
                    q.remove(p)
                    p.mlfq_level = max(0, p.mlfq_level - 1)
                    p.quantum_used = 0
                    promoted.append(p)
            for p in promoted:
                self.add_to_ready(p)

    def get_queue_levels_display(self) -> List[List[str]]:
        return [[f"P{p.pid}" for p in q] for q in self.queues]
