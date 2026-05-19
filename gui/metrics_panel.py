"""Real-time metrics dashboard with pyqtgraph charts."""
from __future__ import annotations

import pyqtgraph as pg
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QFrame, QGridLayout, QLabel, QVBoxLayout, QWidget

from metrics.metrics import MetricsSnapshot


class MetricCard(QFrame):
    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        self.setObjectName("panel")
        layout = QVBoxLayout(self)
        self.title = QLabel(title)
        self.title.setObjectName("section")
        self.value = QLabel("—")
        self.value.setStyleSheet("font-size: 22px; font-weight: bold; color: #58a6ff;")
        self.value.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.title)
        layout.addWidget(self.value)

    def set_value(self, text: str) -> None:
        self.value.setText(text)


class MetricsPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)

        grid = QGridLayout()
        self.cards = {
            "awt": MetricCard("Avg Waiting Time"),
            "att": MetricCard("Avg Turnaround Time"),
            "art": MetricCard("Avg Response Time"),
            "cpu": MetricCard("CPU Utilization"),
            "tp": MetricCard("Throughput"),
            "cs": MetricCard("Context Switches"),
            "aql": MetricCard("Avg Queue Length"),
            "co": MetricCard("Completion Order"),
        }
        keys = list(self.cards.keys())
        for i, key in enumerate(keys):
            grid.addWidget(self.cards[key], i // 4, i % 4)
        layout.addLayout(grid)

        pg.setConfigOptions(antialias=True)
        self.util_plot = pg.PlotWidget(title="CPU Utilization %")
        self.util_plot.setBackground("#0d1117")
        self.util_plot.showGrid(x=True, y=True, alpha=0.2)
        self.util_curve = self.util_plot.plot(pen=pg.mkPen("#3fb950", width=2))

        self.tp_plot = pg.PlotWidget(title="Throughput (proc/time)")
        self.tp_plot.setBackground("#0d1117")
        self.tp_plot.showGrid(x=True, y=True, alpha=0.2)
        self.tp_curve = self.tp_plot.plot(pen=pg.mkPen("#58a6ff", width=2))

        charts = QGridLayout()
        charts.addWidget(self.util_plot, 0, 0)
        charts.addWidget(self.tp_plot, 0, 1)
        layout.addLayout(charts)

    def update_metrics(self, snap: MetricsSnapshot) -> None:
        self.cards["awt"].set_value(f"{snap.avg_waiting_time:.2f}")
        self.cards["att"].set_value(f"{snap.avg_turnaround_time:.2f}")
        self.cards["art"].set_value(f"{snap.avg_response_time:.2f}")
        self.cards["cpu"].set_value(f"{snap.cpu_utilization:.1f}%")
        self.cards["tp"].set_value(f"{snap.throughput:.4f}")
        self.cards["cs"].set_value(str(snap.context_switches))
        self.cards["aql"].set_value(f"{snap.avg_queue_length:.2f}")
        order = ", ".join(f"P{p}" for p in snap.completion_order) or "—"
        self.cards["co"].set_value(order[:40] + ("…" if len(order) > 40 else ""))

    def update_charts(self, times: list, util: list, throughput: list) -> None:
        if times:
            self.util_curve.setData(times, util)
            self.tp_curve.setData(times, throughput)
