"""Process management table widget."""
from __future__ import annotations

from typing import Callable, List, Optional

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor
from PyQt5.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QHeaderView,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.process import Process, ProcessState
from gui.styles import STATE_COLORS


class ProcessTableWidget(QWidget):
    edit_requested = pyqtSignal(int)
    delete_requested = pyqtSignal(int)

    COLUMNS = [
        "PID", "Arrival", "Burst", "Remaining", "Priority",
        "State", "WT", "TAT", "RT", "Completion",
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        btn_row = QHBoxLayout()
        self.btn_add = QPushButton("+ Add Process")
        self.btn_add.setObjectName("primary")
        self.btn_edit = QPushButton("Edit Selected")
        self.btn_delete = QPushButton("Delete Selected")
        self.btn_delete.setObjectName("danger")
        btn_row.addWidget(self.btn_add)
        btn_row.addWidget(self.btn_edit)
        btn_row.addWidget(self.btn_delete)
        btn_row.addStretch()
        layout.addLayout(btn_row)

        self.table = QTableWidget(0, len(self.COLUMNS))
        self.table.setHorizontalHeaderLabels(self.COLUMNS)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

        self.btn_edit.clicked.connect(self._on_edit)
        self.btn_delete.clicked.connect(self._on_delete)

    def _on_edit(self):
        pid = self._selected_pid()
        if pid is not None:
            self.edit_requested.emit(pid)

    def _on_delete(self):
        pid = self._selected_pid()
        if pid is not None:
            self.delete_requested.emit(pid)

    def _selected_pid(self) -> Optional[int]:
        row = self.table.currentRow()
        if row < 0:
            return None
        item = self.table.item(row, 0)
        return int(item.text()) if item else None

    def refresh(self, processes: List[Process], completed: List[Process]) -> None:
        all_procs = sorted(processes + completed, key=lambda p: p.pid)
        self.table.setRowCount(len(all_procs))
        for row, p in enumerate(all_procs):
            values = [
                str(p.pid), str(p.arrival_time), str(p.burst_time),
                str(p.remaining_time), str(p.priority), p.state.value,
                str(p.waiting_time if p.waiting_time else "-"),
                str(p.turnaround_time if p.turnaround_time else "-"),
                str(p.response_time if p.response_time >= 0 else "-"),
                str(p.completion_time if p.completion_time >= 0 else "-"),
            ]
            for col, val in enumerate(values):
                item = QTableWidgetItem(val)
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                item.setTextAlignment(Qt.AlignCenter)
                if col == 5:
                    color = STATE_COLORS.get(p.state.value, "#8b949e")
                    item.setForeground(QColor(color))
                self.table.setItem(row, col, item)
