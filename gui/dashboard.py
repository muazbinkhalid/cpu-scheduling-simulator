"""Sidebar navigation and control dashboard."""
from __future__ import annotations

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import (
    QButtonGroup,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from algorithms.base import AlgorithmType


class SidebarWidget(QFrame):
    page_changed = pyqtSignal(int)
    algorithm_changed = pyqtSignal(object)
    quantum_changed = pyqtSignal(int)
    speed_changed = pyqtSignal(int)
    theme_toggle = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(240)
        layout = QVBoxLayout(self)

        title = QLabel("CPU Scheduler")
        title.setObjectName("title")
        layout.addWidget(title)
        subtitle = QLabel("Adaptive Simulator")
        subtitle.setStyleSheet("color: #8b949e; font-size: 11px;")
        layout.addWidget(subtitle)
        layout.addSpacing(16)

        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        nav_items = [
            ("📊 Simulation", 0),
            ("📋 Processes", 1),
            ("📈 Metrics", 2),
            ("🧠 Adaptive", 3),
            ("📝 Logs", 4),
        ]
        for text, idx in nav_items:
            btn = QPushButton(text)
            btn.setObjectName("nav")
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, i=idx: self.page_changed.emit(i))
            self.nav_group.addButton(btn, idx)
            layout.addWidget(btn)
        self.nav_group.button(0).setChecked(True)

        layout.addSpacing(24)
        algo_label = QLabel("ALGORITHM")
        algo_label.setObjectName("section")
        layout.addWidget(algo_label)

        self.algo_combo = QComboBox()
        for a in AlgorithmType:
            self.algo_combo.addItem(a.value, a)
        self.algo_combo.currentIndexChanged.connect(self._on_algo)
        layout.addWidget(self.algo_combo)

        q_label = QLabel("TIME QUANTUM")
        q_label.setObjectName("section")
        layout.addWidget(q_label)
        self.quantum_spin = QSpinBox()
        self.quantum_spin.setRange(1, 50)
        self.quantum_spin.setValue(2)
        self.quantum_spin.valueChanged.connect(self.quantum_changed.emit)
        layout.addWidget(self.quantum_spin)

        speed_label = QLabel("SIMULATION SPEED")
        speed_label.setObjectName("section")
        layout.addWidget(speed_label)
        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setRange(1, 10)
        self.speed_slider.setValue(5)
        self.speed_slider.valueChanged.connect(self.speed_changed.emit)
        layout.addWidget(self.speed_slider)

        layout.addStretch()
        self.theme_btn = QPushButton("🌓 Toggle Theme")
        self.theme_btn.clicked.connect(self.theme_toggle.emit)
        layout.addWidget(self.theme_btn)

    def _on_algo(self):
        algo = self.algo_combo.currentData()
        if algo:
            self.algorithm_changed.emit(algo)

    def current_algorithm(self) -> AlgorithmType:
        return self.algo_combo.currentData()
