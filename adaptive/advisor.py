"""Adaptive feedback system for scheduling recommendations."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, TYPE_CHECKING

from algorithms.base import AlgorithmType

if TYPE_CHECKING:
    from core.process import Process


@dataclass
class Recommendation:
    algorithm: AlgorithmType
    confidence: float
    reasons: List[str] = field(default_factory=list)
    parameter_hints: List[str] = field(default_factory=list)

    def summary(self) -> str:
        lines = [
            f"Recommended: {self.algorithm.value}",
            f"Confidence: {self.confidence:.0%}",
            "",
            "Reasons:",
        ]
        for r in self.reasons:
            lines.append(f"  • {r}")
        if self.parameter_hints:
            lines.append("")
            lines.append("Parameter suggestions:")
            for h in self.parameter_hints:
                lines.append(f"  • {h}")
        return "\n".join(lines)


class AdaptiveAdvisor:
    """Analyzes workload and recommends optimal scheduling algorithm."""

    def __init__(self) -> None:
        self.starvation_threshold = 15
        self.long_burst_threshold = 10
        self.short_burst_threshold = 4

    def analyze(
        self,
        processes: List["Process"],
        completed: List["Process"],
        current_time: int,
        ready_count: int,
        algorithm: AlgorithmType,
        time_quantum: int,
    ) -> Recommendation:
        active = [p for p in processes if p.state.value != "Completed"]
        all_p = processes + completed
        if not all_p:
            return Recommendation(
                algorithm=AlgorithmType.FCFS,
                confidence=0.5,
                reasons=["No processes loaded. FCFS is a simple baseline."],
            )

        bursts = [p.burst_time for p in all_p]
        priorities = [p.priority for p in all_p]
        arrivals = [p.arrival_time for p in all_p]

        avg_burst = sum(bursts) / len(bursts)
        max_burst = max(bursts)
        min_burst = min(bursts)
        burst_variance = sum((b - avg_burst) ** 2 for b in bursts) / len(bursts)
        priority_spread = max(priorities) - min(priorities) if priorities else 0
        arrival_cluster = max(arrivals) - min(arrivals) if len(arrivals) > 1 else 0

        waiting_procs = [p for p in active if p.waiting_time > 0]
        max_wait = max((p.waiting_time for p in active), default=0)
        starving = [p for p in active if p.waiting_time >= self.starvation_threshold]

        cpu_bound = sum(1 for b in bursts if b >= self.long_burst_threshold)
        io_bound = sum(1 for b in bursts if b <= self.short_burst_threshold)
        cpu_ratio = cpu_bound / len(bursts)
        io_ratio = io_bound / len(bursts)

        scores = {a: 0.0 for a in AlgorithmType}
        reasons_map = {a: [] for a in AlgorithmType}

        if arrival_cluster <= 2 and len(all_p) <= 4:
            scores[AlgorithmType.FCFS] += 2
            reasons_map[AlgorithmType.FCFS].append(
                "Processes arrive close together with small workload — FCFS is fair and simple."
            )

        if avg_burst <= self.short_burst_threshold and burst_variance < 4:
            scores[AlgorithmType.SJF] += 3
            scores[AlgorithmType.SRTF] += 2.5
            reasons_map[AlgorithmType.SJF].append(
                f"Average burst time is low ({avg_burst:.1f}) — SJF minimizes waiting time."
            )
            reasons_map[AlgorithmType.SRTF].append(
                "Short bursts with variance suggest preemptive SRTF for responsiveness."
            )

        if burst_variance > 20 or (max_burst > 2 * avg_burst):
            scores[AlgorithmType.SRTF] += 2
            scores[AlgorithmType.ROUND_ROBIN] += 2.5
            reasons_map[AlgorithmType.ROUND_ROBIN].append(
                "Workload contains many long CPU-bound processes — Round Robin prevents starvation."
            )

        if priority_spread >= 2:
            scores[AlgorithmType.PRIORITY_P] += 2.5
            scores[AlgorithmType.PRIORITY_NP] += 1.5
            reasons_map[AlgorithmType.PRIORITY_P].append(
                f"Priority spread ({priority_spread}) indicates priority scheduling is appropriate."
            )

        if len(all_p) >= 5 and cpu_ratio > 0.4:
            scores[AlgorithmType.ROUND_ROBIN] += 2
            reasons_map[AlgorithmType.ROUND_ROBIN].append(
                f"{cpu_ratio:.0%} of processes are CPU-bound — time-sharing improves fairness."
            )

        if io_ratio > 0.5 or (len(all_p) >= 4 and burst_variance > 10):
            scores[AlgorithmType.MLFQ] += 3
            reasons_map[AlgorithmType.MLFQ].append(
                "Mixed I/O-bound and CPU-bound workload — MLFQ adapts via feedback queues."
            )

        if starving:
            scores[AlgorithmType.ROUND_ROBIN] += 3
            scores[AlgorithmType.MLFQ] += 2
            reasons_map[AlgorithmType.ROUND_ROBIN].append(
                f"Starvation detected: {len(starving)} process(es) waiting ≥ {self.starvation_threshold} units."
            )

        if max_wait > self.starvation_threshold:
            scores[AlgorithmType.MLFQ] += 2
            reasons_map[AlgorithmType.MLFQ].append(
                f"Excessive waiting time (max={max_wait}) — MLFQ aging prevents starvation."
            )

        best = max(scores, key=scores.get)
        max_score = scores[best]
        total = sum(scores.values()) or 1
        confidence = min(0.95, max_score / total + 0.2)

        hints: List[str] = []
        if best == AlgorithmType.ROUND_ROBIN:
            q = max(2, int(avg_burst / 2))
            hints.append(f"Suggested time quantum: {q} (≈ half of average burst)")
        if best == AlgorithmType.MLFQ:
            hints.append("Use 3 queues with quantums [2, 4, 8] and aging interval 5")
        if best == AlgorithmType.SJF:
            hints.append("Ensure burst times are known or estimated accurately")

        if algorithm != best:
            reasons_map[best].append(
                f"Current algorithm ({algorithm.value}) may be suboptimal for this workload."
            )

        return Recommendation(
            algorithm=best,
            confidence=confidence,
            reasons=reasons_map[best] or ["Balanced workload — default recommendation."],
            parameter_hints=hints,
        )

    def detect_issues(
        self,
        processes: List["Process"],
        current_time: int,
    ) -> List[str]:
        issues = []
        for p in processes:
            if p.state.value == "Ready" and p.waiting_time >= self.starvation_threshold:
                issues.append(f"⚠ Starvation risk: P{p.pid} waiting {p.waiting_time} units")
            if p.waiting_time > p.burst_time * 2 and p.state.value != "Completed":
                issues.append(f"⚠ Excessive wait: P{p.pid} (WT={p.waiting_time})")
        return issues
