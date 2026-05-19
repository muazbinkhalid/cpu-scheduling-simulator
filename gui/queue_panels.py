"""Queue visualization panels."""
from __future__ import annotations

from typing import List, Optional

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from core.process import Process, ProcessState
from gui.styles import STATE_COLORS


class ProcessChip(QLabel):
    def __init__(self, process: Process, parent=None):
        super().__init__(f"P{process.pid}", parent)
        self.setAlignment(Qt.AlignCenter)
        self.setMinimumSize(48, 32)
        self.setStyleSheet(f"""
            QLabel {{
                background-color: {process.color};
                color: #0d1117;
                border-radius: 6px;
                font-weight: bold;
                padding: 4px 8px;
            }}
        """)


class QueuePanel(QFrame):
    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        self.setObjectName("panel")
        layout = QVBoxLayout(self)
        self.title_label = QLabel(title)
        self.title_label.setObjectName("section")
        layout.addWidget(self.title_label)
        self.chips_layout = QHBoxLayout()
        self.chips_layout.setAlignment(Qt.AlignLeft)
        layout.addLayout(self.chips_layout)
        self.empty_label = QLabel("— empty —")
        self.empty_label.setStyleSheet("color: #6e7681; font-style: italic;")
        layout.addWidget(self.empty_label)

    def set_processes(self, processes: List[Process], idle: bool = False) -> None:
        while self.chips_layout.count():
            item = self.chips_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        if idle and not processes:
            self.empty_label.setText("CPU IDLE")
            self.empty_label.setStyleSheet("color: #f85149; font-weight: bold;")
            self.empty_label.show()
            return
        if not processes:
            self.empty_label.setText("— empty —")
            self.empty_label.setStyleSheet("color: #6e7681; font-style: italic;")
            self.empty_label.show()
            return
        self.empty_label.hide()
        for p in processes:
            self.chips_layout.addWidget(ProcessChip(p))


class RunningPanel(QueuePanel):
    def __init__(self, parent=None):
        super().__init__("▶ RUNNING", parent)

    def set_running(self, process: Optional[Process], idle: bool = False) -> None:
        procs = [process] if process else []
        self.set_processes(procs, idle=idle and not process)


class MLFQQueuePanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("panel")
        self._layout = QVBoxLayout(self)
        title = QLabel("MLFQ QUEUE LEVELS")
        title.setObjectName("section")
        self._layout.addWidget(title)
        self._level_layouts: List[QHBoxLayout] = []

    def set_levels(self, levels: List[List[str]], processes: List[Process]) -> None:
        pid_map = {p.pid: p for p in processes}
        while self._layout.count() > 1:
            item = self._layout.takeAt(1)
            if item.widget():
                item.widget().deleteLater()
        for i, pids in enumerate(levels):
            row = QFrame()
            row_layout = QHBoxLayout(row)
            row_layout.addWidget(QLabel(f"Q{i}:"))
            for label in pids:
                pid = int(label.replace("P", ""))
                p = pid_map.get(pid)
                if p:
                    row_layout.addWidget(ProcessChip(p))
            row_layout.addStretch()
            self._layout.addWidget(row)
