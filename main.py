#!/usr/bin/env python3
"""
Real-Time Interactive CPU Scheduling Simulator with Adaptive Feedback
Final Year CCP Project — Operating Systems

Entry point for the application.
"""
import sys

from PyQt5.QtWidgets import QApplication

from gui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("CPU Scheduling Simulator")
    app.setOrganizationName("OS-CCP")
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
