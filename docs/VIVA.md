# Viva Questions & Answers

## 1. What is CPU scheduling?

**Answer:** CPU scheduling is the mechanism by which the operating system selects which process from the ready queue should be allocated the CPU. It aims to optimize turnaround time, waiting time, CPU utilization, and fairness.

## 2. What is the difference between preemptive and non-preemptive scheduling?

**Answer:** In **non-preemptive** scheduling, a process holds the CPU until it terminates or switches to waiting. In **preemptive** scheduling, the OS can forcibly remove a running process (e.g., when a higher-priority process arrives or a time quantum expires).

## 3. Explain FCFS and its drawbacks.

**Answer:** First Come First Served executes processes in arrival order. Drawbacks include the **convoy effect** (short jobs wait behind long ones), poor average waiting time with mixed burst lengths, and no preemption.

## 4. Why is SJF optimal for average waiting time?

**Answer:** SJF minimizes average waiting time for a given set of jobs when all jobs are available simultaneously, because executing the shortest job first reduces the wait of more processes. It requires knowledge of burst times.

## 5. What is SRTF?

**Answer:** Shortest Remaining Time First is the preemptive version of SJF. At each decision point, the process with the smallest remaining burst time runs. It can reduce average waiting time but increases context switches.

## 6. How does Round Robin work?

**Answer:** Each process gets a fixed **time quantum**. If it doesn't finish within the quantum, it is preempted and moved to the back of the ready queue. RR provides fairness and good response time for time-sharing systems.

## 7. What is MLFQ?

**Answer:** Multilevel Feedback Queue uses multiple priority queues with different time quantums. Processes start in the highest queue; on quantum expiry they demote to lower queues. **Aging** prevents starvation by promoting long-waiting processes.

## 8. What is starvation and how do you prevent it?

**Answer:** Starvation occurs when a process waits indefinitely because higher-priority processes keep arriving. Prevention methods include **aging** (gradually increasing priority), Round Robin fairness, and MLFQ promotion.

## 9. Define turnaround time, waiting time, and response time.

**Answer:**
- **Turnaround Time** = Completion Time − Arrival Time
- **Waiting Time** = Turnaround Time − Burst Time
- **Response Time** = First execution start − Arrival Time

## 10. What is CPU utilization?

**Answer:** CPU utilization = (Busy Time / Total Time) × 100%. It measures how efficiently the CPU is used versus idle time.

## 11. What is throughput?

**Answer:** Throughput is the number of processes completed per unit time. Higher throughput means more work completed in a given period.

## 12. What is a context switch?

**Answer:** A context switch saves the state of the current process and loads the state of another. It has overhead (cache flush, TLB miss) and is counted as a performance metric in our simulator.

## 13. How does your adaptive module work?

**Answer:** The `AdaptiveAdvisor` analyzes burst statistics, priority spread, CPU/IO-bound ratios, and starvation indicators. It scores each algorithm and recommends the best fit with human-readable explanations (rule-based expert system).

## 14. Why did you use PyQt5?

**Answer:** PyQt5 provides native widgets, stylesheets for dark themes, signals/slots for real-time updates, and integrates with matplotlib and pyqtgraph for professional visualizations.

## 15. Explain your project architecture.

**Answer:** We use a **Strategy Pattern** for algorithms, a central **SimulationEngine** for time-step execution, **Qt signals** for GUI updates, and separate modules for metrics, adaptive advice, and utilities (export/persistence).

## 16. What is the convoy effect?

**Answer:** In FCFS, one long CPU-bound process delays all processes behind it in the ready queue, like a slow vehicle causing a convoy on a road.

## 17. When would you recommend Round Robin?

**Answer:** When fairness and response time matter, especially with many interactive/time-sharing processes or when burst times are similar and moderate.

## 18. What is time quantum and how do you choose it?

**Answer:** Time quantum is the maximum CPU time a process gets in RR before preemption. Too large → behaves like FCFS; too small → excessive context switches. Our advisor suggests quantum ≈ half the average burst time.

## 19. Difference between priority preemptive and non-preemptive?

**Answer:** Non-preemptive: priority checked only when CPU becomes free. Preemptive: a higher-priority arrival can immediately preempt the running process.

## 20. How do you handle dynamic process addition during simulation?

**Answer:** `SimulationEngine.add_process()` creates a process and, if arrival time ≤ current clock, immediately places it in the scheduler's ready queue via `on_arrival()`. The `_sync_ready_queue()` safety net ensures consistency.

## 21. What design patterns did you use?

**Answer:** Strategy (algorithms), Observer (Qt signals), Factory (`ALGORITHM_MAP`), and modular separation of concerns (MVC-like: engine = model, GUI = view).

## 22. How is the Gantt chart generated?

**Answer:** Each time a process starts/stops running, we record `(pid, start, end)` entries. Matplotlib renders colored bars with a live time indicator.

## 23. What metrics does your simulator compute?

**Answer:** Average waiting/turnaround/response time, CPU utilization, throughput, context switch count, average queue length, and completion order.

## 24. What is I/O-bound vs CPU-bound workload?

**Answer:** **CPU-bound** processes have long burst times (compute-heavy). **I/O-bound** processes have short bursts (frequent I/O waits). MLFQ and RR suit mixed workloads; SJF suits short predictable bursts.

## 25. Limitations of your simulator?

**Answer:** Single CPU only, no actual I/O wait simulation, burst times must be provided (no prediction), simplified context switch cost (count only, no time overhead), and rule-based (not ML) adaptive recommendations.
