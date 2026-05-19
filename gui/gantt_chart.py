"""Animated Gantt chart widget."""
from __future__ import annotations

from typing import List, Optional

from matplotlib.patches import Rectangle

from core.simulation import GanttEntry
from gui.matplotlib_widget import MplCanvas


class GanttChartWidget(MplCanvas):
    def __init__(self, parent=None):
        super().__init__(parent, width=8, height=2.5, dpi=100)
        self._color_map = {}

    def update_chart(
        self,
        entries: List[GanttEntry],
        current_time: int,
        open_entry: Optional[GanttEntry] = None,
        color_map: Optional[dict] = None,
    ) -> None:
        if color_map:
            self._color_map = color_map
        self.clear_plot()
        ax = self.axes
        all_entries = list(entries)
        if open_entry and open_entry.end > open_entry.start:
            all_entries.append(open_entry)

        if not all_entries and current_time == 0:
            ax.text(0.5, 0.5, "Gantt chart will appear during simulation",
                    ha="center", va="center", color="#8b949e", transform=ax.transAxes)
            self.draw()
            return

        y_pos = 0.4
        height = 0.5
        max_time = max(current_time, 1)
        for entry in all_entries:
            if entry.end <= entry.start:
                continue
            pid = entry.pid
            label = "IDLE" if pid < 0 else f"P{pid}"
            color = "#30363d" if pid < 0 else self._color_map.get(pid, "#58a6ff")
            width = entry.end - entry.start
            rect = Rectangle(
                (entry.start, y_pos), width, height,
                linewidth=1, edgecolor="#e6edf3", facecolor=color, alpha=0.9,
            )
            ax.add_patch(rect)
            if width >= 0.8:
                ax.text(
                    entry.start + width / 2, y_pos + height / 2, label,
                    ha="center", va="center", color="white", fontsize=9, fontweight="bold",
                )
            max_time = max(max_time, entry.end)

        ax.set_xlim(0, max(max_time + 1, 5))
        ax.set_ylim(0, 1.2)
        ax.set_xlabel("Time")
        ax.set_title("Live Gantt Chart", fontsize=11, pad=8)
        ax.set_yticks([])
        if current_time > 0:
            ax.axvline(x=current_time, color="#f85149", linestyle="--", linewidth=1.5, alpha=0.8)
        self.fig.tight_layout()
        self.draw()
