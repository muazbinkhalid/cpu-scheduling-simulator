"""Matplotlib canvas embedded in PyQt5."""
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class MplCanvas(FigureCanvas):
    def __init__(self, parent=None, width=5, height=3, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi, facecolor="#0d1117")
        self.axes = self.fig.add_subplot(111)
        super().__init__(self.fig)
        self.setParent(parent)
        self._style_axes()

    def _style_axes(self):
        self.axes.set_facecolor("#0d1117")
        self.axes.tick_params(colors="#8b949e")
        for spine in self.axes.spines.values():
            spine.set_color("#30363d")
        self.axes.xaxis.label.set_color("#8b949e")
        self.axes.yaxis.label.set_color("#8b949e")
        self.axes.title.set_color("#e6edf3")

    def clear_plot(self):
        self.axes.clear()
        self._style_axes()
