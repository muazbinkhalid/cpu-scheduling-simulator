"""Process model for CPU scheduling simulation."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class ProcessState(Enum):
    NEW = "New"
    READY = "Ready"
    RUNNING = "Running"
    WAITING = "Waiting"
    COMPLETED = "Completed"
    TERMINATED = "Terminated"


@dataclass
class Process:
    pid: int
    arrival_time: int
    burst_time: int
    priority: int = 0
    remaining_time: int = field(init=False)
    state: ProcessState = ProcessState.NEW
    completion_time: int = -1
    waiting_time: int = 0
    turnaround_time: int = 0
    response_time: int = -1
    first_run_time: int = -1
    mlfq_level: int = 0
    quantum_used: int = 0
    total_wait_accumulated: int = 0
    color: str = "#4fc3f7"

    def __post_init__(self) -> None:
        self.remaining_time = self.burst_time

    def clone_for_edit(self) -> "Process":
        p = Process(
            pid=self.pid,
            arrival_time=self.arrival_time,
            burst_time=self.burst_time,
            priority=self.priority,
        )
        p.remaining_time = self.remaining_time
        p.state = self.state
        p.completion_time = self.completion_time
        p.waiting_time = self.waiting_time
        p.turnaround_time = self.turnaround_time
        p.response_time = self.response_time
        p.first_run_time = self.first_run_time
        p.mlfq_level = self.mlfq_level
        p.quantum_used = self.quantum_used
        p.color = self.color
        return p

    def reset(self) -> None:
        self.remaining_time = self.burst_time
        self.state = ProcessState.NEW
        self.completion_time = -1
        self.waiting_time = 0
        self.turnaround_time = 0
        self.response_time = -1
        self.first_run_time = -1
        self.mlfq_level = 0
        self.quantum_used = 0
        self.total_wait_accumulated = 0

    def to_dict(self) -> dict:
        return {
            "pid": self.pid,
            "arrival_time": self.arrival_time,
            "burst_time": self.burst_time,
            "priority": self.priority,
            "remaining_time": self.remaining_time,
            "state": self.state.value,
            "completion_time": self.completion_time,
            "waiting_time": self.waiting_time,
            "turnaround_time": self.turnaround_time,
            "response_time": self.response_time,
            "mlfq_level": self.mlfq_level,
            "color": self.color,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Process":
        p = cls(
            pid=int(data["pid"]),
            arrival_time=int(data["arrival_time"]),
            burst_time=int(data["burst_time"]),
            priority=int(data.get("priority", 0)),
        )
        if "remaining_time" in data:
            p.remaining_time = int(data["remaining_time"])
        if "state" in data:
            try:
                p.state = ProcessState(data["state"])
            except ValueError:
                p.state = ProcessState.NEW
        p.completion_time = int(data.get("completion_time", -1))
        p.waiting_time = int(data.get("waiting_time", 0))
        p.turnaround_time = int(data.get("turnaround_time", 0))
        p.response_time = int(data.get("response_time", -1))
        p.mlfq_level = int(data.get("mlfq_level", 0))
        p.color = data.get("color", p.color)
        return p


PROCESS_COLORS = [
    "#4fc3f7", "#81c784", "#ffb74d", "#e57373", "#ba68c8",
    "#4dd0e1", "#fff176", "#f06292", "#7986cb", "#a1887f",
]


def assign_color(pid: int) -> str:
    return PROCESS_COLORS[pid % len(PROCESS_COLORS)]
