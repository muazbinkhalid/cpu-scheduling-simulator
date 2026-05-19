"""Application stylesheets — dark and light themes."""

DARK_THEME = """
QMainWindow, QWidget {
    background-color: #0f1419;
    color: #e6edf3;
    font-family: 'Segoe UI', 'SF Pro Display', sans-serif;
    font-size: 13px;
}
QFrame#sidebar {
    background-color: #161b22;
    border-right: 1px solid #30363d;
}
QFrame#panel {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 8px;
}
QLabel#title {
    font-size: 18px;
    font-weight: bold;
    color: #58a6ff;
}
QLabel#section {
    font-size: 12px;
    font-weight: bold;
    color: #8b949e;
    text-transform: uppercase;
}
QPushButton {
    background-color: #21262d;
    color: #e6edf3;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 8px 14px;
    min-height: 20px;
}
QPushButton:hover {
    background-color: #30363d;
    border-color: #58a6ff;
}
QPushButton:pressed { background-color: #388bfd33; }
QPushButton#primary {
    background-color: #238636;
    border-color: #238636;
    font-weight: bold;
}
QPushButton#primary:hover { background-color: #2ea043; }
QPushButton#danger {
    background-color: #da3633;
    border-color: #da3633;
}
QPushButton#nav {
    text-align: left;
    padding-left: 16px;
}
QPushButton#nav:checked {
    background-color: #388bfd22;
    border-left: 3px solid #58a6ff;
}
QTableWidget {
    background-color: #0d1117;
    gridline-color: #30363d;
    border: 1px solid #30363d;
    border-radius: 6px;
    selection-background-color: #388bfd44;
}
QHeaderView::section {
    background-color: #21262d;
    color: #8b949e;
    padding: 6px;
    border: none;
    font-weight: bold;
}
QComboBox, QSpinBox, QLineEdit {
    background-color: #0d1117;
    border: 1px solid #30363d;
    border-radius: 4px;
    padding: 6px;
    color: #e6edf3;
}
QComboBox::drop-down { border: none; }
QProgressBar {
    border: 1px solid #30363d;
    border-radius: 4px;
    text-align: center;
    background-color: #0d1117;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #238636, stop:1 #58a6ff);
    border-radius: 3px;
}
QTextEdit, QListWidget {
    background-color: #0d1117;
    border: 1px solid #30363d;
    border-radius: 6px;
    color: #8b949e;
}
QScrollBar:vertical {
    background: #161b22;
    width: 10px;
    border-radius: 5px;
}
QScrollBar::handle:vertical {
    background: #30363d;
    border-radius: 5px;
    min-height: 20px;
}
QGroupBox {
    border: 1px solid #30363d;
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 8px;
    font-weight: bold;
}
QGroupBox::title {
    subcontrol-origin: margin;
    color: #58a6ff;
    padding: 0 6px;
}
QSlider::groove:horizontal {
    height: 6px;
    background: #30363d;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    width: 16px;
    margin: -5px 0;
    background: #58a6ff;
    border-radius: 8px;
}
"""

LIGHT_THEME = """
QMainWindow, QWidget {
    background-color: #f6f8fa;
    color: #24292f;
    font-family: 'Segoe UI', sans-serif;
    font-size: 13px;
}
QFrame#sidebar {
    background-color: #ffffff;
    border-right: 1px solid #d0d7de;
}
QFrame#panel {
    background-color: #ffffff;
    border: 1px solid #d0d7de;
    border-radius: 8px;
}
QLabel#title { font-size: 18px; font-weight: bold; color: #0969da; }
QPushButton {
    background-color: #f6f8fa;
    border: 1px solid #d0d7de;
    border-radius: 6px;
    padding: 8px 14px;
}
QPushButton#primary { background-color: #2da44e; color: white; }
QTableWidget { background-color: white; gridline-color: #d0d7de; }
"""

STATE_COLORS = {
    "New": "#6e7681",
    "Ready": "#d29922",
    "Running": "#3fb950",
    "Waiting": "#db6d28",
    "Completed": "#58a6ff",
    "Terminated": "#8b949e",
}
