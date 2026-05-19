"""Performance metrics collection and analysis."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from core.process import Process


@dataclass
class MetricsSnapshot:
    avg_waiting_time: float = 0.0
    avg_turnaround_time: float = 0.0
    avg_response_time: float = 0.0
    cpu_utilization: float = 0.0
    throughput: float = 0.0
    context_switches: int = 0
    completion_order: List[int] = field(default_factory=list)
    avg_queue_length: float = 0.0
    total_processes: int = 0
    completed_processes: int = 0


class MetricsCollector:
    """Collects and computes scheduling performance metrics."""

    def __init__(self) -> None:
        self.history_utilization: List[float] = []
        self.history_throughput: List[float] = []
        self.history_time: List[int] = []
        self.reset()

    def reset(self) -> None:
        self.snapshot = MetricsSnapshot()
        self.history_utilization.clear()
        self.history_throughput.clear()
        self.history_time.clear()

    def record_tick(
        self,
        busy_time: int,
        current_time: int,
        completed_count: int,
    ) -> None:
        if current_time <= 0:
            return
        util = (busy_time / current_time) * 100.0
        throughput = completed_count / current_time if current_time > 0 else 0.0
        self.history_utilization.append(util)
        self.history_throughput.append(throughput)
        self.history_time.append(current_time)
        self.snapshot.cpu_utilization = util
        self.snapshot.throughput = throughput

    def finalize(
        self,
        processes: List["Process"],
        completed: List["Process"],
        context_switches: int,
        busy_time: int,
        total_time: int,
        completion_order: List[int],
        queue_samples: List[int],
    ) -> MetricsSnapshot:
        n = len(completed)
        if n > 0:
            self.snapshot.avg_waiting_time = sum(p.waiting_time for p in completed) / n
            self.snapshot.avg_turnaround_time = sum(p.turnaround_time for p in completed) / n
            responses = [p.response_time for p in completed if p.response_time >= 0]
            self.snapshot.avg_response_time = sum(responses) / len(responses) if responses else 0.0
        self.snapshot.context_switches = context_switches
        self.snapshot.completion_order = list(completion_order)
        self.snapshot.completed_processes = n
        self.snapshot.total_processes = len(processes)
        if total_time > 0:
            self.snapshot.cpu_utilization = (busy_time / total_time) * 100.0
            self.snapshot.throughput = n / total_time
        if queue_samples:
            self.snapshot.avg_queue_length = sum(queue_samples) / len(queue_samples)
        return self.snapshot

    def get_live_metrics(
        self,
        completed: List["Process"],
        context_switches: int,
        busy_time: int,
        current_time: int,
        queue_samples: List[int],
        completion_order: List[int],
    ) -> MetricsSnapshot:
        snap = MetricsSnapshot()
        n = len(completed)
        if n > 0:
            snap.avg_waiting_time = sum(p.waiting_time for p in completed) / n
            snap.avg_turnaround_time = sum(p.turnaround_time for p in completed) / n
            responses = [p.response_time for p in completed if p.response_time >= 0]
            snap.avg_response_time = sum(responses) / len(responses) if responses else 0.0
        snap.context_switches = context_switches
        snap.completion_order = list(completion_order)
        snap.completed_processes = n
        if current_time > 0:
            snap.cpu_utilization = (busy_time / current_time) * 100.0
            snap.throughput = n / current_time
        if queue_samples:
            snap.avg_queue_length = sum(queue_samples) / len(queue_samples)
        return snap
