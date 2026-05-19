"""Base scheduler interface for all CPU scheduling algorithms."""
from __future__ import annotations

from abc import ABC, abstractmethod
from enum import Enum
from typing import List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from core.process import Process


class AlgorithmType(Enum):
    FCFS = "FCFS (First Come First Served)"
    SJF = "SJF Non-Preemptive"
    SRTF = "SRTF (Preemptive SJF)"
    PRIORITY_NP = "Priority Non-Preemptive"
    PRIORITY_P = "Priority Preemptive"
    ROUND_ROBIN = "Round Robin"
    MLFQ = "Multilevel Feedback Queue"


class BaseScheduler(ABC):
    """Abstract base class for CPU scheduling algorithms."""

    name: str = "Base"
    preemptive: bool = False

    def __init__(self, time_quantum: int = 2) -> None:
        self.time_quantum = time_quantum
        self.ready_queue: List["Process"] = []
        self.current_quantum_used: int = 0

    def reset(self) -> None:
        self.ready_queue.clear()
        self.current_quantum_used = 0

    def add_to_ready(self, process: "Process") -> None:
        if process not in self.ready_queue:
            self.ready_queue.append(process)

    def remove_from_ready(self, process: "Process") -> None:
        if process in self.ready_queue:
            self.ready_queue.remove(process)

    @abstractmethod
    def on_arrival(self, process: "Process", current_time: int) -> None:
        """Handle newly arrived process."""

    @abstractmethod
    def select_next(
        self,
        running: Optional["Process"],
        current_time: int,
    ) -> Optional["Process"]:
        """Select next process to run; None means CPU idle."""

    @abstractmethod
    def on_preempt(self, process: "Process", current_time: int) -> None:
        """Called when running process is preempted."""

    def on_complete(self, process: "Process", current_time: int) -> None:
        """Called when process completes execution."""
        self.remove_from_ready(process)

    def on_tick_end(self, running: Optional["Process"], current_time: int) -> None:
        """Hook after each time unit."""

    def quantum_expired(self, running: "Process") -> bool:
        if not hasattr(self, "uses_quantum") or not self.uses_quantum:
            return False
        return self.current_quantum_used >= self.time_quantum

    def get_ready_display(self) -> List[str]:
        return [f"P{p.pid}" for p in self.ready_queue]
