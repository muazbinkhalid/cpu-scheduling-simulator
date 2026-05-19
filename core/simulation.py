"""Real-time CPU scheduling simulation engine."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Tuple

from PyQt5.QtCore import QObject, pyqtSignal

from algorithms import ALGORITHM_MAP
from algorithms.base import AlgorithmType, BaseScheduler
from core.process import Process, ProcessState, assign_color
from metrics.metrics import MetricsCollector


@dataclass
class GanttEntry:
    pid: int
    start: int
    end: int
    label: str = ""

    @property
    def duration(self) -> int:
        return self.end - self.start


class SimulationEngine(QObject):
    """Step-based CPU scheduling simulator with dynamic process management."""

    tick = pyqtSignal(int)
    state_changed = pyqtSignal()
    log_message = pyqtSignal(str)
    context_switch = pyqtSignal(int, int)
    process_completed = pyqtSignal(int)
    simulation_finished = pyqtSignal()
    gantt_updated = pyqtSignal()

    def __init__(self) -> None:
        super().__init__()
        self.processes: List[Process] = []
        self.completed: List[Process] = []
        self.current_time: int = 0
        self.running: Optional[Process] = None
        self.algorithm: AlgorithmType = AlgorithmType.FCFS
        self.scheduler: BaseScheduler = self._create_scheduler()
        self.time_quantum: int = 2
        self.mlfq_queues: int = 3
        self.mlfq_quantums: List[int] = [2, 4, 8]
        self.mlfq_aging: int = 5
        self.metrics = MetricsCollector()
        self.gantt_chart: List[GanttEntry] = []
        self._gantt_open: Optional[GanttEntry] = None
        self.context_switch_count: int = 0
        self.is_paused: bool = True
        self.is_finished: bool = False
        self.step_mode: bool = False
        self._next_pid: int = 1
        self.completion_order: List[int] = []
        self.queue_length_samples: List[int] = []
        self.busy_time: int = 0
        self.total_ticks: int = 0
        self._idle_this_tick: bool = False

    def _create_scheduler(self) -> BaseScheduler:
        factory = ALGORITHM_MAP[self.algorithm]
        if self.algorithm == AlgorithmType.ROUND_ROBIN:
            return factory(time_quantum=self.time_quantum)
        if self.algorithm == AlgorithmType.MLFQ:
            return factory(
                time_quantum=self.time_quantum,
                num_queues=self.mlfq_queues,
                quantums=list(self.mlfq_quantums),
                aging_interval=self.mlfq_aging,
            )
        if self.algorithm in (AlgorithmType.PRIORITY_NP, AlgorithmType.PRIORITY_P):
            return factory()
        return factory()

    def set_algorithm(self, algo: AlgorithmType, preserve_state: bool = True) -> None:
        old_ready = list(self.scheduler.ready_queue) if preserve_state else []
        self.algorithm = algo
        self.scheduler = self._create_scheduler()
        if preserve_state:
            for p in self.processes:
                if p.state == ProcessState.READY:
                    self.scheduler.on_arrival(p, self.current_time)
            if self.running and self.running.state == ProcessState.RUNNING:
                self.scheduler.on_arrival(self.running, self.current_time)
        self.log_message.emit(f"Algorithm changed to {algo.value}")

    def set_time_quantum(self, q: int) -> None:
        self.time_quantum = max(1, q)
        if hasattr(self.scheduler, "time_quantum"):
            self.scheduler.time_quantum = self.time_quantum
        from algorithms.rr import RoundRobinScheduler
        if isinstance(self.scheduler, RoundRobinScheduler):
            self.scheduler.time_quantum = self.time_quantum
        self.log_message.emit(f"Time quantum set to {self.time_quantum}")

    def configure_mlfq(self, num_queues: int, quantums: List[int], aging: int) -> None:
        self.mlfq_queues = num_queues
        self.mlfq_quantums = quantums
        self.mlfq_aging = aging
        from algorithms.mlfq import MLFQScheduler
        if isinstance(self.scheduler, MLFQScheduler):
            self.scheduler.configure(num_queues, quantums, aging)
        self.log_message.emit(f"MLFQ configured: {num_queues} queues, quantums={quantums}")

    def add_process(
        self,
        arrival: int,
        burst: int,
        priority: int = 0,
    ) -> Process:
        p = Process(
            pid=self._next_pid,
            arrival_time=arrival,
            burst_time=burst,
            priority=priority,
        )
        p.color = assign_color(p.pid)
        self._next_pid += 1
        self.processes.append(p)
        if arrival <= self.current_time and not self.is_finished:
            p.state = ProcessState.READY
            self.scheduler.on_arrival(p, self.current_time)
        self.log_message.emit(f"Added P{p.pid} (AT={arrival}, BT={burst}, PR={priority})")
        self.state_changed.emit()
        return p

    def remove_process(self, pid: int) -> bool:
        for i, p in enumerate(self.processes):
            if p.pid == pid:
                if p == self.running:
                    self._close_gantt()
                    self.running = None
                self.scheduler.remove_from_ready(p)
                self.processes.pop(i)
                if p.state == ProcessState.COMPLETED:
                    self.completed = [c for c in self.completed if c.pid != pid]
                self.log_message.emit(f"Removed P{pid}")
                self.state_changed.emit()
                return True
        return False

    def update_process(
        self,
        pid: int,
        arrival: Optional[int] = None,
        burst: Optional[int] = None,
        priority: Optional[int] = None,
    ) -> bool:
        p = self.get_process(pid)
        if not p or p.state == ProcessState.COMPLETED:
            return False
        if arrival is not None:
            p.arrival_time = arrival
        if burst is not None:
            diff = burst - p.burst_time
            p.burst_time = burst
            p.remaining_time = max(0, p.remaining_time + diff)
        if priority is not None:
            p.priority = priority
        self.log_message.emit(f"Updated P{pid}")
        self.state_changed.emit()
        return True

    def get_process(self, pid: int) -> Optional[Process]:
        for p in self.processes + self.completed:
            if p.pid == pid:
                return p
        return None

    def reset(self) -> None:
        self.processes.clear()
        self.completed.clear()
        self.current_time = 0
        self.running = None
        self.scheduler.reset()
        self.metrics.reset()
        self.gantt_chart.clear()
        self._gantt_open = None
        self.context_switch_count = 0
        self.is_paused = True
        self.is_finished = False
        self._next_pid = 1
        self.completion_order.clear()
        self.queue_length_samples.clear()
        self.busy_time = 0
        self.total_ticks = 0
        self.log_message.emit("Simulation reset")
        self.state_changed.emit()

    def load_sample_processes(self) -> None:
        self.reset()
        samples = [
            (0, 8, 2), (1, 4, 1), (2, 9, 3), (3, 5, 2), (4, 3, 1),
        ]
        for at, bt, pr in samples:
            self.add_process(at, bt, pr)
        self.is_paused = True

    def start(self) -> None:
        if not self.processes:
            return
        self.is_paused = False
        self.is_finished = False
        self._activate_arrivals()
        self.log_message.emit("Simulation started")

    def pause(self) -> None:
        self.is_paused = True
        self.log_message.emit("Simulation paused")

    def resume(self) -> None:
        if not self.is_finished:
            self.is_paused = False
            self.log_message.emit("Simulation resumed")

    def step(self, force: bool = False) -> bool:
        """Advance simulation by one time unit. Returns False if finished."""
        if self.is_finished:
            return False
        if self.is_paused and not force:
            return True
        self._activate_arrivals()
        self._idle_this_tick = False

        from algorithms.mlfq import MLFQScheduler

        if self.running is not None and isinstance(self.scheduler, MLFQScheduler):
            q_limit = self.scheduler._get_quantum(self.running)
            if self.running.quantum_used >= q_limit:
                self.scheduler.on_quantum_expired(self.running)

        prev_running = self.running
        selected = self.scheduler.select_next(self.running, self.current_time)

        if selected != self.running:
            if self.running is not None:
                self.scheduler.on_preempt(self.running, self.current_time)
                self.running.state = ProcessState.READY
                self._close_gantt()
            if selected is not None:
                if prev_running is not None and selected.pid != prev_running.pid:
                    self.context_switch_count += 1
                    self.context_switch.emit(
                        prev_running.pid if prev_running else -1,
                        selected.pid,
                    )
                self.running = selected
                self.scheduler.remove_from_ready(selected)
                selected.state = ProcessState.RUNNING
                if selected.first_run_time < 0:
                    selected.first_run_time = self.current_time
                    selected.response_time = self.current_time - selected.arrival_time
                self._open_gantt(selected.pid)
                self.log_message.emit(f"P{selected.pid} now running")
            else:
                if self.running is not None:
                    self.context_switch_count += 1
                self.running = None
                self._close_gantt()
                self._idle_this_tick = True
                self.log_message.emit("CPU idle")

        ready_count = len(self.scheduler.ready_queue)
        if self.running:
            ready_count += 0
        self.queue_length_samples.append(ready_count + (1 if self.running else 0))

        if self.running:
            self.running.remaining_time -= 1
            self.running.quantum_used += 1
            if hasattr(self.scheduler, "current_quantum_used"):
                self.scheduler.current_quantum_used = self.running.quantum_used
            self.busy_time += 1

            if self.running.remaining_time <= 0:
                self._complete_process(self.running)
                self.running = None
                self.scheduler.current_quantum_used = 0

        for p in self.scheduler.ready_queue:
            if p.state == ProcessState.READY:
                p.waiting_time += 1
                p.total_wait_accumulated += 1

        self.scheduler.on_tick_end(self.running, self.current_time)
        if self._gantt_open and self.running:
            self._gantt_open.end = self.current_time + 1
        elif self._gantt_open and not self.running:
            self._gantt_open.end = self.current_time + 1

        self.current_time += 1
        self.total_ticks += 1
        self.metrics.record_tick(self.busy_time, self.current_time, len(self.completed))

        if self._all_done():
            self._close_gantt()
            self.is_finished = True
            self.is_paused = True
            self._finalize_metrics()
            self.simulation_finished.emit()
            self.log_message.emit("Simulation completed")
        else:
            self._check_preemption()

        self.tick.emit(self.current_time)
        self.state_changed.emit()
        self.gantt_updated.emit()
        return not self.is_finished

    def _check_preemption(self) -> None:
        if not self.scheduler.preemptive:
            return
        if self.running is None:
            return
        selected = self.scheduler.select_next(self.running, self.current_time)
        if selected and selected.pid != self.running.pid:
            pass

    def _activate_arrivals(self) -> None:
        for p in self.processes:
            if p.state == ProcessState.NEW and p.arrival_time <= self.current_time:
                p.state = ProcessState.READY
                self.scheduler.on_arrival(p, self.current_time)
                self.log_message.emit(f"P{p.pid} arrived")
        self._sync_ready_queue()

    def _sync_ready_queue(self) -> None:
        """Ensure every READY process is present in the scheduler's ready queue."""
        from algorithms.rr import RoundRobinScheduler
        from algorithms.mlfq import MLFQScheduler

        for p in self.processes:
            if p.state != ProcessState.READY:
                continue
            if p is self.running:
                continue
            in_queue = p in self.scheduler.ready_queue
            if not in_queue:
                self.scheduler.on_arrival(p, self.current_time)

    def _complete_process(self, p: Process) -> None:
        self._close_gantt()
        p.state = ProcessState.COMPLETED
        p.completion_time = self.current_time
        p.turnaround_time = p.completion_time - p.arrival_time
        p.waiting_time = p.turnaround_time - p.burst_time
        self.completed.append(p)
        self.completion_order.append(p.pid)
        self.scheduler.on_complete(p, self.current_time)
        self.process_completed.emit(p.pid)
        self.log_message.emit(f"P{p.pid} completed")

    def _all_done(self) -> bool:
        active = [p for p in self.processes if p.state != ProcessState.COMPLETED]
        return len(active) == 0 and self.running is None

    def _open_gantt(self, pid: int) -> None:
        label = "IDLE" if pid < 0 else f"P{pid}"
        self._gantt_open = GanttEntry(pid=pid, start=self.current_time, end=self.current_time, label=label)

    def _close_gantt(self) -> None:
        if self._gantt_open:
            self._gantt_open.end = self.current_time
            if self._gantt_open.end > self._gantt_open.start or self._gantt_open.pid < 0:
                if self.gantt_chart and self.gantt_chart[-1].pid == self._gantt_open.pid:
                    if self.gantt_chart[-1].end == self._gantt_open.start:
                        self.gantt_chart[-1].end = self._gantt_open.end
                    else:
                        self.gantt_chart.append(self._gantt_open)
                else:
                    self.gantt_chart.append(self._gantt_open)
            self._gantt_open = None
        self.gantt_updated.emit()

    def _finalize_metrics(self) -> None:
        self.metrics.finalize(
            processes=self.processes + self.completed,
            completed=self.completed,
            context_switches=self.context_switch_count,
            busy_time=self.busy_time,
            total_time=self.current_time,
            completion_order=self.completion_order,
            queue_samples=self.queue_length_samples,
        )

    def get_snapshot(self) -> dict:
        return {
            "algorithm": self.algorithm.name,
            "time_quantum": self.time_quantum,
            "mlfq_queues": self.mlfq_queues,
            "mlfq_quantums": self.mlfq_quantums,
            "mlfq_aging": self.mlfq_aging,
            "current_time": self.current_time,
            "processes": [p.to_dict() for p in self.processes + self.completed],
            "gantt": [
                {"pid": g.pid, "start": g.start, "end": g.end}
                for g in self.gantt_chart
            ],
            "context_switches": self.context_switch_count,
        }

    def load_snapshot(self, data: dict) -> None:
        self.reset()
        algo_name = data.get("algorithm", "FCFS")
        for a in AlgorithmType:
            if a.name == algo_name or a.value == algo_name:
                self.algorithm = a
                break
        self.time_quantum = int(data.get("time_quantum", 2))
        self.mlfq_queues = int(data.get("mlfq_queues", 3))
        self.mlfq_quantums = list(data.get("mlfq_quantums", [2, 4, 8]))
        self.mlfq_aging = int(data.get("mlfq_aging", 5))
        self.scheduler = self._create_scheduler()
        max_pid = 0
        for pd in data.get("processes", []):
            p = Process.from_dict(pd)
            max_pid = max(max_pid, p.pid)
            self.processes.append(p)
            if p.state == ProcessState.COMPLETED:
                self.completed.append(p)
        self._next_pid = max_pid + 1
        self.current_time = int(data.get("current_time", 0))
        self.context_switch_count = int(data.get("context_switches", 0))
        for g in data.get("gantt", []):
            self.gantt_chart.append(
                GanttEntry(pid=g["pid"], start=g["start"], end=g["end"])
            )
        self.state_changed.emit()
