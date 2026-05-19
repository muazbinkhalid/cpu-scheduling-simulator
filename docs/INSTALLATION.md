# Installation Guide

## System Requirements

| Component | Minimum |
|-----------|---------|
| OS | Windows 10+, macOS 10.15+, Linux |
| Python | 3.10 or higher |
| RAM | 4 GB |
| Display | 1280×800 |

## Step 1: Install Python

Download Python from [python.org](https://www.python.org/downloads/). During installation on Windows, check **"Add Python to PATH"**.

Verify:
```bash
python3 --version
```

## Step 2: Clone or Extract Project

```bash
cd "/path/to/OS project"
```

## Step 3: Create Virtual Environment

```bash
python3 -m venv venv
```

**Windows (Command Prompt):**
```cmd
venv\Scripts\activate
```

**Windows (PowerShell):**
```powershell
venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
source venv/bin/activate
```

## Step 4: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Dependencies

| Package | Purpose |
|---------|---------|
| PyQt5 | GUI framework |
| matplotlib | Gantt chart |
| pyqtgraph | Real-time metrics plots |
| numpy | Numerical support |
| reportlab | PDF export |

## Step 5: Run Application

```bash
python main.py
```

## Troubleshooting

### `ModuleNotFoundError: No module named 'PyQt5'`
Ensure the virtual environment is activated, then run `pip install PyQt5`.

### macOS: App crashes on launch
Install Qt platform plugin:
```bash
brew install qt@5
```

### Linux: `xcb` plugin error
```bash
sudo apt install python3-pyqt5
```

### PDF export fails
```bash
pip install reportlab
```

## Running Without GUI (Algorithm Test)

```bash
python -c "
from core.simulation import SimulationEngine
from algorithms.base import AlgorithmType
e = SimulationEngine()
e.load_sample_processes()
for _ in range(100):
    if not e.step(): break
print('Completed:', len(e.completed))
"
```
