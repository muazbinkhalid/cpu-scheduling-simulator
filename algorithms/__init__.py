from algorithms.base import BaseScheduler, AlgorithmType
from algorithms.fcfs import FCFSScheduler
from algorithms.sjf import SJFScheduler
from algorithms.srtf import SRTFScheduler
from algorithms.priority import PriorityScheduler
from algorithms.rr import RoundRobinScheduler
from algorithms.mlfq import MLFQScheduler

ALGORITHM_MAP = {
    AlgorithmType.FCFS: FCFSScheduler,
    AlgorithmType.SJF: SJFScheduler,
    AlgorithmType.SRTF: SRTFScheduler,
    AlgorithmType.PRIORITY_NP: lambda: PriorityScheduler(preemptive=False),
    AlgorithmType.PRIORITY_P: lambda: PriorityScheduler(preemptive=True),
    AlgorithmType.ROUND_ROBIN: RoundRobinScheduler,
    AlgorithmType.MLFQ: MLFQScheduler,
}

__all__ = [
    "BaseScheduler",
    "AlgorithmType",
    "FCFSScheduler",
    "SJFScheduler",
    "SRTFScheduler",
    "PriorityScheduler",
    "RoundRobinScheduler",
    "MLFQScheduler",
    "ALGORITHM_MAP",
]
