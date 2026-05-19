# Real-Time Interactive CPU Scheduling Simulator with Adaptive Feedback

A **Final Year CCP (Complex Computing Problem)** project for Operating Systems — a professional, real-time CPU scheduling simulator built with **Python 3** and **PyQt5**.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![PyQt5](https://img.shields.io/badge/GUI-PyQt5-green)
![License](https://img.shields.io/badge/License-Academic-lightgrey)

## Features

### Scheduling Algorithms (7)
| Algorithm | Type |
|-----------|------|
| FCFS | Non-preemptive |
| SJF | Non-preemptive |
| SRTF | Preemptive |
| Priority | Non-preemptive & Preemptive |
| Round Robin | Preemptive (configurable quantum) |
| MLFQ | Multilevel Feedback Queue with aging |

### GUI
- Dark/Light theme toggle
- Sidebar navigation
- Live Gantt chart (matplotlib)
- CPU utilization & throughput graphs (pyqtgraph)
- Ready / Running / Waiting / Completed queue panels
- Real-time metrics dashboard
- Process table with add/edit/delete at runtime

### Adaptive System
- Starvation detection
- CPU-bound vs I/O-bound workload analysis
- Algorithm recommendation with explanations
- Parameter optimization hints

### Extra
- PDF report export
- Save/Load simulation (JSON)
- Simulation speed control
- Step-by-step & auto-play modes
- Keyboard shortcuts (Space, S, R, N)
- Sound notification on completion

## Quick Start

```bash
cd "OS project"
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Project Structure

```
OS project/
├── main.py                 # Entry point
├── scheduler.py            # Scheduler API re-exports
├── requirements.txt
├── core/
│   ├── process.py          # Process model
│   └── simulation.py       # Simulation engine
├── algorithms/             # Scheduling algorithms
├── gui/                    # PyQt5 interface
├── adaptive/               # Adaptive advisor
├── metrics/                # Performance metrics
├── utils/                  # Export, persistence, logging
└── docs/                   # Documentation
```

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| Space | Start / Pause |
| S | Single step |
| R | Reset |
| N | New process |

## Documentation

- [Installation Guide](docs/INSTALLATION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Flowcharts](docs/FLOWCHARTS.md)
- [Viva Q&A](docs/VIVA.md)

## Authors

Operating Systems — Final Year CCP Project
