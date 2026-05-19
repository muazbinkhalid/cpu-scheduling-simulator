# Flowcharts

## Main Simulation Loop

```mermaid
flowchart TD
    A[Start / Timer Tick] --> B{Paused or Finished?}
    B -->|Yes| Z[Return]
    B -->|No| C[Activate Arrivals]
    C --> D[Sync Ready Queue]
    D --> E[MLFQ Quantum Check]
    E --> F[select_next from Scheduler]
    F --> G{Selected != Running?}
    G -->|Yes| H[Preempt Old / Dispatch New]
    G -->|No| I[Continue Running]
    H --> J[Execute 1 Time Unit]
    I --> J
    J --> K{Remaining <= 0?}
    K -->|Yes| L[Complete Process]
    K -->|No| M[Update Waiting Times]
    L --> M
    M --> N[Increment Clock]
    N --> O{All Done?}
    O -->|Yes| P[Finalize Metrics]
    O -->|No| Q[Emit GUI Signals]
    P --> Q
    Q --> Z
```

## Process State Transitions

```mermaid
stateDiagram-v2
    [*] --> New
    New --> Ready : arrival_time <= clock
    Ready --> Running : selected by scheduler
    Running --> Ready : preempted
    Running --> Completed : remaining_time = 0
    Completed --> [*]
```

## Round Robin Scheduling

```mermaid
flowchart TD
    A[select_next called] --> B{Running and quantum not expired?}
    B -->|Yes| C[Return running]
    B -->|No| D{Queue empty?}
    D -->|Yes| E[Return None - CPU idle]
    D -->|No| F[Return front of queue]
    F --> G[Simulation preempts old process to back]
    G --> H[Remove selected from queue front]
    H --> I[Run selected process]
```

## Adaptive Advisor

```mermaid
flowchart TD
    A[Analyze Workload] --> B[Compute burst statistics]
    B --> C[Detect CPU/IO bound ratio]
    C --> D[Check starvation]
    D --> E[Score each algorithm]
    E --> F[Select highest score]
    F --> G[Generate reasons and hints]
    G --> H[Return Recommendation]
```

## MLFQ Queue Promotion/Demotion

```mermaid
flowchart TD
    A[Process in Q_i running] --> B{Quantum used >= limit?}
    B -->|No| C[Continue on CPU]
    B -->|Yes| D[Demote to Q_i+1]
    D --> E[Add to lower queue tail]
    E --> F[Select from highest non-empty Q]
    F --> G{Aging interval elapsed?}
    G -->|Yes| H[Promote long-waiting processes]
    G -->|No| I[Next tick]
    H --> I
```

## GUI Event Flow

```mermaid
flowchart LR
  User[User Action] --> MW[MainWindow]
  MW --> SE[SimulationEngine]
  SE -->|signals| MW
  MW --> Gantt[GanttChart]
  MW --> Metrics[MetricsPanel]
  MW --> Advisor[AdaptivePanel]
  MW --> Table[ProcessTable]
```
