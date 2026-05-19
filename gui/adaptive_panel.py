"""Adaptive feedback recommendation panel."""
from __future__ import annotations

from PyQt5.QtWidgets import QFrame, QLabel, QPushButton, QTextEdit, QVBoxLayout, QWidget

from adaptive.advisor import Recommendation


class AdaptivePanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)

        header = QLabel("🧠 Adaptive Scheduling Advisor")
        header.setObjectName("title")
        layout.addWidget(header)

        self.issues_label = QLabel("")
        self.issues_label.setWordWrap(True)
        self.issues_label.setStyleSheet("color: #f85149;")
        layout.addWidget(self.issues_label)

        self.recommendation_text = QTextEdit()
        self.recommendation_text.setReadOnly(True)
        self.recommendation_text.setMinimumHeight(200)
        layout.addWidget(self.recommendation_text)

        self.btn_apply = QPushButton("Apply Recommended Algorithm")
        self.btn_apply.setObjectName("primary")
        layout.addWidget(self.btn_apply)

    def show_recommendation(self, rec: Recommendation) -> None:
        self.recommendation_text.setPlainText(rec.summary())

    def show_issues(self, issues: list) -> None:
        if issues:
            self.issues_label.setText("\n".join(issues))
        else:
            self.issues_label.setText("✓ No critical issues detected")
