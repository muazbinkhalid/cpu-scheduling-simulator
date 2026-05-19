"""Main application window."""
from __future__ import annotations

import os

from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QKeySequence
from PyQt5.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSpinBox,
    QStackedWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from adaptive.advisor import AdaptiveAdvisor
from algorithms.base import AlgorithmType
from algorithms.mlfq import MLFQScheduler
from core.process import ProcessState
from core.simulation import SimulationEngine
from gui.adaptive_panel import AdaptivePanel
from gui.dashboard import SidebarWidget
from gui.gantt_chart import GanttChartWidget
from gui.metrics_panel import MetricsPanel
from gui.process_table import ProcessTableWidget
from gui.queue_panels import MLFQQueuePanel, QueuePanel, RunningPanel
from gui.styles import DARK_THEME, LIGHT_THEME
from metrics.metrics import MetricsCollector
from utils.export import export_pdf_report
from utils.logger import SimulationLogger
from utils.persistence import load_simulation, save_simulation


class ProcessDialog(QDialog):
    def __init__(self, parent=None, pid=None, arrival=0, burst=5, priority=0):
        super().__init__(parent)
        self.setWindowTitle("Edit Process" if pid else "Add Process")
        form = QFormLayout(self)
        self.arrival = QSpinBox()
        self.arrival.setRange(0, 9999)
        self.arrival.setValue(arrival)
        self.burst = QSpinBox()
        self.burst.setRange(1, 9999)
        self.burst.setValue(burst)
        self.priority = QSpinBox()
        self.priority.setRange(0, 20)
        self.priority.setValue(priority)
        form.addRow("Arrival Time:", self.arrival)
        form.addRow("Burst Time:", self.burst)
        form.addRow("Priority (lower=higher):", self.priority)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)


class MLFQConfigDialog(QDialog):
    def __init__(self, num_queues=3, quantums=None, aging=5, parent=None):
        super().__init__(parent)
        self.setWindowTitle("MLFQ Configuration")
        quantums = quantums or [2, 4, 8]
        layout = QFormLayout(self)
        self.num_queues = QSpinBox()
        self.num_queues.setRange(1, 8)
        self.num_queues.setValue(num_queues)
        self.aging = QSpinBox()
        self.aging.setRange(1, 100)
        self.aging.setValue(aging)
        self.quantum_spins = []
        for i in range(8):
            sp = QSpinBox()
            sp.setRange(1, 100)
            sp.setValue(quantums[i] if i < len(quantums) else 2 ** i)
            self.quantum_spins.append(sp)
            layout.addRow(f"Queue {i} Quantum:", sp)
        layout.addRow("Number of Queues:", self.num_queues)
        layout.addRow("Aging Interval:", self.aging)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def get_config(self):
        n = self.num_queues.value()
        return n, [self.quantum_spins[i].value() for i in range(n)], self.aging.value()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Real-Time Interactive CPU Scheduling Simulator")
        self.resize(1400, 900)
        self.engine = SimulationEngine()
        self.advisor = AdaptiveAdvisor()
        self.logger = SimulationLogger()
        self._dark = True
        self._speed = 5
        self._step_mode = False

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_timer_tick)

        self._build_ui()
        self._connect_signals()
        self.setStyleSheet(DARK_THEME)
        self.engine.load_sample_processes()
        self._refresh_all()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.sidebar = SidebarWidget()
        root.addWidget(self.sidebar)

        content = QVBoxLayout()
        content.setContentsMargins(12, 12, 12, 12)

        toolbar = QHBoxLayout()
        self.btn_start = QPushButton("▶ Start")
        self.btn_start.setObjectName("primary")
        self.btn_pause = QPushButton("⏸ Pause")
        self.btn_resume = QPushButton("⏵ Resume")
        self.btn_step = QPushButton("⏭ Step")
        self.btn_reset = QPushButton("↺ Reset")
        self.btn_reset.setObjectName("danger")
        self.btn_sample = QPushButton("Load Sample")
        self.btn_save = QPushButton("💾 Save")
        self.btn_load = QPushButton("📂 Load")
        self.btn_export = QPushButton("📄 Export PDF")
        self.btn_mlfq = QPushButton("⚙ MLFQ Config")
        for b in [self.btn_start, self.btn_pause, self.btn_resume, self.btn_step,
                  self.btn_reset, self.btn_sample, self.btn_save, self.btn_load,
                  self.btn_export, self.btn_mlfq]:
            toolbar.addWidget(b)
        toolbar.addStretch()
        self.time_label = QLabel("Time: 0")
        self.time_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #58a6ff;")
        toolbar.addWidget(self.time_label)
        content.addLayout(toolbar)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        content.addWidget(self.progress)

        self.stack = QStackedWidget()

        sim_page = QWidget()
        sim_layout = QVBoxLayout(sim_page)
        queues_row = QHBoxLayout()
        self.running_panel = RunningPanel()
        self.ready_panel = QueuePanel("READY QUEUE")
        self.waiting_panel = QueuePanel("WAITING")
        self.completed_panel = QueuePanel("COMPLETED")
        queues_row.addWidget(self.running_panel)
        queues_row.addWidget(self.ready_panel)
        queues_row.addWidget(self.waiting_panel)
        queues_row.addWidget(self.completed_panel)
        sim_layout.addLayout(queues_row)
        self.mlfq_panel = MLFQQueuePanel()
        sim_layout.addWidget(self.mlfq_panel)
        self.gantt = GanttChartWidget()
        sim_layout.addWidget(self.gantt)
        self.stack.addWidget(sim_page)

        proc_page = QWidget()
        proc_layout = QVBoxLayout(proc_page)
        self.process_table = ProcessTableWidget()
        proc_layout.addWidget(self.process_table)
        self.stack.addWidget(proc_page)

        self.metrics_panel = MetricsPanel()
        self.stack.addWidget(self.metrics_panel)

        self.adaptive_panel = AdaptivePanel()
        self.stack.addWidget(self.adaptive_panel)

        log_page = QWidget()
        log_layout = QVBoxLayout(log_page)
        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        log_layout.addWidget(self.log_view)
        self.stack.addWidget(log_page)

        content.addWidget(self.stack)
        root.addLayout(content, 1)

    def _connect_signals(self):
        self.sidebar.page_changed.connect(self.stack.setCurrentIndex)
        self.sidebar.algorithm_changed.connect(self._on_algorithm_change)
        self.sidebar.quantum_changed.connect(self.engine.set_time_quantum)
        self.sidebar.speed_changed.connect(self._on_speed_change)
        self.sidebar.theme_toggle.connect(self._toggle_theme)

        self.btn_start.clicked.connect(self._start)
        self.btn_pause.clicked.connect(self._pause)
        self.btn_resume.clicked.connect(self._resume)
        self.btn_step.clicked.connect(self._step_once)
        self.btn_reset.clicked.connect(self._reset)
        self.btn_sample.clicked.connect(self._load_sample)
        self.btn_save.clicked.connect(self._save)
        self.btn_load.clicked.connect(self._load)
        self.btn_export.clicked.connect(self._export_pdf)
        self.btn_mlfq.clicked.connect(self._configure_mlfq)

        self.process_table.btn_add.clicked.connect(self._add_process)
        self.process_table.edit_requested.connect(self._edit_process)
        self.process_table.delete_requested.connect(self._delete_process)
        self.adaptive_panel.btn_apply.clicked.connect(self._apply_recommendation)

        self.engine.state_changed.connect(self._refresh_all)
        self.engine.tick.connect(self._on_tick)
        self.engine.log_message.connect(self._on_log)
        self.engine.simulation_finished.connect(self._on_finished)
        self.engine.context_switch.connect(
            lambda a, b: self._on_log(f"Context switch: P{a} → P{b}")
        )

    def _on_speed_change(self, val: int):
        self._speed = val
        interval = max(50, 600 - val * 55)
        if self._timer.isActive():
            self._timer.setInterval(interval)

    def _on_algorithm_change(self, algo: AlgorithmType):
        self.engine.set_algorithm(algo)
        self.mlfq_panel.setVisible(algo == AlgorithmType.MLFQ)

    def _toggle_theme(self):
        self._dark = not self._dark
        self.setStyleSheet(DARK_THEME if self._dark else LIGHT_THEME)

    def _start(self):
        if not self.engine.processes:
            QMessageBox.warning(self, "No Processes", "Add processes before starting.")
            return
        self.engine.start()
        interval = max(50, 600 - self._speed * 55)
        self._timer.start(interval)

    def _pause(self):
        self.engine.pause()
        self._timer.stop()

    def _resume(self):
        self.engine.resume()
        if not self.engine.is_paused:
            interval = max(50, 600 - self._speed * 55)
            self._timer.start(interval)

    def _step_once(self):
        self._timer.stop()
        self.engine.step(force=True)

    def _reset(self):
        self._timer.stop()
        self.engine.reset()
        self.logger.clear()
        self.log_view.clear()

    def _load_sample(self):
        self._reset()
        self.engine.load_sample_processes()
        self._refresh_all()

    def _on_timer_tick(self):
        if not self.engine.is_paused and not self.engine.is_finished:
            self.engine.step()

    def _on_tick(self, t: int):
        self.time_label.setText(f"Time: {t}")
        total_burst = sum(p.burst_time for p in self.engine.processes + self.engine.completed)
        if total_burst > 0:
            self.progress.setValue(min(100, int(t / total_burst * 100)))

    def _on_finished(self):
        self._timer.stop()
        try:
            from PyQt5.QtWidgets import QApplication
            QApplication.beep()
        except Exception:
            pass

    def _on_log(self, msg: str):
        entry = self.logger.log(msg)
        self.log_view.append(entry)

    def _add_process(self):
        dlg = ProcessDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            self.engine.add_process(
                dlg.arrival.value(), dlg.burst.value(), dlg.priority.value()
            )

    def _edit_process(self, pid: int):
        p = self.engine.get_process(pid)
        if not p:
            return
        dlg = ProcessDialog(self, pid=p.pid, arrival=p.arrival_time,
                            burst=p.burst_time, priority=p.priority)
        if dlg.exec_() == QDialog.Accepted:
            self.engine.update_process(
                pid, dlg.arrival.value(), dlg.burst.value(), dlg.priority.value()
            )

    def _delete_process(self, pid: int):
        self.engine.remove_process(pid)

    def _configure_mlfq(self):
        dlg = MLFQConfigDialog(
            self.engine.mlfq_queues, self.engine.mlfq_quantums,
            self.engine.mlfq_aging, self,
        )
        if dlg.exec_() == QDialog.Accepted:
            n, quants, aging = dlg.get_config()
            self.engine.configure_mlfq(n, quants, aging)

    def _apply_recommendation(self):
        rec = self.advisor.analyze(
            self.engine.processes, self.engine.completed,
            self.engine.current_time, len(self.engine.scheduler.ready_queue),
            self.engine.algorithm, self.engine.time_quantum,
        )
        idx = self.sidebar.algo_combo.findData(rec.algorithm)
        if idx >= 0:
            self.sidebar.algo_combo.setCurrentIndex(idx)
        self.engine.set_algorithm(rec.algorithm)

    def _save(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save Simulation", "", "JSON (*.json)")
        if path:
            save_simulation(path, self.engine.get_snapshot())

    def _load(self):
        path, _ = QFileDialog.getOpenFileName(self, "Load Simulation", "", "JSON (*.json)")
        if path:
            data = load_simulation(path)
            self.engine.load_snapshot(data)

    def _export_pdf(self):
        snap = self.engine.metrics.get_live_metrics(
            self.engine.completed, self.engine.context_switch_count,
            self.engine.busy_time, self.engine.current_time,
            self.engine.queue_length_samples, self.engine.completion_order,
        )
        rec = self.advisor.analyze(
            self.engine.processes, self.engine.completed,
            self.engine.current_time, 0, self.engine.algorithm, self.engine.time_quantum,
        )
        path, _ = QFileDialog.getSaveFileName(self, "Export PDF", "report.pdf", "PDF (*.pdf)")
        if path:
            export_pdf_report(path, {
                "algorithm": self.engine.algorithm.value,
                "metrics": {
                    "avg_waiting_time": snap.avg_waiting_time,
                    "avg_turnaround_time": snap.avg_turnaround_time,
                    "avg_response_time": snap.avg_response_time,
                    "cpu_utilization": snap.cpu_utilization,
                    "throughput": snap.throughput,
                    "context_switches": snap.context_switches,
                    "avg_queue_length": snap.avg_queue_length,
                    "completion_order": snap.completion_order,
                },
                "processes": [p.to_dict() for p in self.engine.processes + self.engine.completed],
                "recommendation": rec.summary(),
            })
            QMessageBox.information(self, "Export", f"Report saved to {path}")

    def _refresh_all(self):
        e = self.engine
        color_map = {p.pid: p.color for p in e.processes + e.completed}

        open_gantt = None
        if e.running and e._gantt_open:
            open_gantt = e._gantt_open
        elif e.running:
            from core.simulation import GanttEntry
            open_gantt = GanttEntry(e.running.pid, e.current_time, e.current_time + 1)

        self.gantt.update_chart(e.gantt_chart, e.current_time, open_gantt, color_map)

        from core.process import Process
        ready_procs = [p for p in e.scheduler.ready_queue if isinstance(p, Process)]

        self.running_panel.set_running(e.running, idle=not e.running)
        self.ready_panel.set_processes(ready_procs)
        waiting = [p for p in e.processes if p.state == ProcessState.WAITING]
        self.waiting_panel.set_processes(waiting)
        self.completed_panel.set_processes(e.completed)

        if isinstance(e.scheduler, MLFQScheduler):
            self.mlfq_panel.setVisible(True)
            self.mlfq_panel.set_levels(
                e.scheduler.get_queue_levels_display(),
                e.processes + e.completed,
            )
        else:
            self.mlfq_panel.setVisible(e.algorithm == AlgorithmType.MLFQ)

        self.process_table.refresh(e.processes, e.completed)

        snap = e.metrics.get_live_metrics(
            e.completed, e.context_switch_count, e.busy_time,
            e.current_time, e.queue_length_samples, e.completion_order,
        )
        self.metrics_panel.update_metrics(snap)
        self.metrics_panel.update_charts(
            e.metrics.history_time, e.metrics.history_utilization,
            e.metrics.history_throughput,
        )

        rec = self.advisor.analyze(
            e.processes, e.completed, e.current_time,
            len(ready_procs), e.algorithm, e.time_quantum,
        )
        self.adaptive_panel.show_recommendation(rec)
        issues = self.advisor.detect_issues(e.processes, e.current_time)
        self.adaptive_panel.show_issues(issues)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Space:
            if self.engine.is_paused:
                self._resume() if self.engine.current_time > 0 else self._start()
            else:
                self._pause()
        elif event.key() == Qt.Key_S:
            self._step_once()
        elif event.key() == Qt.Key_R:
            self._reset()
        elif event.key() == Qt.Key_N:
            self._add_process()
        else:
            super().keyPressEvent(event)
