# Architecture Documentation

## Overview

The simulator follows a **modular OOP architecture** with clear separation between the simulation engine, scheduling algorithms, GUI, metrics, and adaptive advisory subsystems.

```
┌─────────────────────────────────────────────────────────────┐
│                     GUI Layer (PyQt5)                        │
│  MainWindow │ Sidebar │ Gantt │ Metrics │ ProcessTable      │
└──────────────────────────┬──────────────────────────────────┘
                           │ Signals/Slots
┌──────────────────────────▼──────────────────────────────────┐
│              SimulationEngine (QObject)                      │
│  • Time-step loop  • Process lifecycle  • Gantt recording    │
└──────────────────────────┬──────────────────────────────────┘
                           │ Strategy Pattern
┌──────────────────────────▼──────────────────────────────────┐
│              BaseScheduler (Abstract)                        │
│  FCFS │ SJF │ SRTF │ Priority │ RR │ MLFQ                   │
└─────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Process (`core/process.py`)

Represents a CPU-bound job with:
- **PID**, arrival time, burst time, priority
- Dynamic **remaining time**, state, waiting/turnaround/response times
- MLFQ-specific: queue level, quantum used

States: `NEW → READY → RUNNING → COMPLETED`

### 2. Simulation Engine (`core/simulation.py`)

Central coordinator that:
1. Advances discrete time units (ticks)
2. Activates arrived processes
3. Delegates scheduling decisions to the active algorithm
4. Handles preemption, completion, context switches
5. Emits Qt signals for GUI updates
6. Maintains Gantt chart history

**Key method:** `step()` — executes one CPU time unit.

### 3. Scheduling Algorithms (`algorithms/`)

Each algorithm extends `BaseScheduler` and implements:
- `on_arrival()` — add process to ready structure
- `select_next()` — choose next process (preemption logic)
- `on_preempt()` — re-queue preempted process
- `on_complete()` — cleanup on termination

Uses the **Strategy Pattern** — algorithms are interchangeable at runtime.

### 4. Metrics Collector (`metrics/metrics.py`)

Computes:
- Average waiting, turnaround, response time
- CPU utilization, throughput
- Context switch count, average queue length
- Completion order

Maintains time-series history for live charts.

### 5. Adaptive Advisor (`adaptive/advisor.py`)

Rule-based expert system analyzing:
- Burst time distribution (CPU vs I/O bound)
- Priority spread
- Starvation indicators
- Waiting time thresholds

Outputs `Recommendation` with algorithm, confidence, and reasoning.

### 6. GUI (`gui/`)

| Module | Responsibility |
|--------|----------------|
| `main_window.py` | Application shell, toolbar, timers |
| `dashboard.py` | Sidebar navigation & controls |
| `gantt_chart.py` | Matplotlib Gantt visualization |
| `metrics_panel.py` | Metric cards + pyqtgraph charts |
| `process_table.py` | Process CRUD table |
| `queue_panels.py` | Visual queue chips |
| `adaptive_panel.py` | Recommendation display |

## Design Patterns

| Pattern | Usage |
|---------|-------|
| Strategy | Interchangeable scheduling algorithms |
| Observer | Qt signals for GUI updates |
| Factory | `ALGORITHM_MAP` creates schedulers |
| Singleton-like | One `SimulationEngine` per window |

## Data Flow

1. User clicks **Start** → `QTimer` fires every N ms
2. Timer calls `SimulationEngine.step()`
3. Engine updates process states, records Gantt
4. `state_changed` signal triggers GUI refresh
5. Metrics and advisor recompute on each tick

## MLFQ Design

- **N priority queues** (Q0 = highest)
- Each queue has its own **time quantum**
- New processes enter Q0
- On quantum expiry: **demote** to next lower queue
- **Aging**: long-waiting processes promoted upward (starvation prevention)

## Threading Model

Single-threaded Qt event loop. Simulation runs on the main thread via `QTimer` — no race conditions on shared process state.

## Extensibility

To add a new algorithm:
1. Create `algorithms/my_algo.py` extending `BaseScheduler`
2. Add enum value to `AlgorithmType`
3. Register in `ALGORITHM_MAP`
4. Add combo box entry (automatic via enum iteration)
