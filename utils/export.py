"""PDF report export."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def export_pdf_report(path: str, data: Dict[str, Any]) -> None:
    doc = SimpleDocTemplate(path, pagesize=A4, rightMargin=50, leftMargin=50, topMargin=50, bottomMargin=50)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "Title",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#1a237e"),
        spaceAfter=20,
    )
    story = []
    story.append(Paragraph("CPU Scheduling Simulation Report", title_style))
    story.append(Paragraph(
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        styles["Normal"],
    ))
    story.append(Spacer(1, 0.3 * inch))

    metrics = data.get("metrics", {})
    metric_rows = [
        ["Metric", "Value"],
        ["Algorithm", data.get("algorithm", "N/A")],
        ["Average Waiting Time", f"{metrics.get('avg_waiting_time', 0):.2f}"],
        ["Average Turnaround Time", f"{metrics.get('avg_turnaround_time', 0):.2f}"],
        ["Average Response Time", f"{metrics.get('avg_response_time', 0):.2f}"],
        ["CPU Utilization", f"{metrics.get('cpu_utilization', 0):.2f}%"],
        ["Throughput", f"{metrics.get('throughput', 0):.4f} proc/unit"],
        ["Context Switches", str(metrics.get("context_switches", 0))],
        ["Avg Queue Length", f"{metrics.get('avg_queue_length', 0):.2f}"],
        ["Completion Order", str(metrics.get("completion_order", []))],
    ]
    t = Table(metric_rows, colWidths=[2.5 * inch, 3 * inch])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3949ab")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#e8eaf6")]),
    ]))
    story.append(Paragraph("Performance Metrics", styles["Heading2"]))
    story.append(t)
    story.append(Spacer(1, 0.3 * inch))

    processes = data.get("processes", [])
    if processes:
        proc_rows = [["PID", "AT", "BT", "PR", "WT", "TAT", "RT", "State"]]
        for p in processes:
            proc_rows.append([
                str(p.get("pid", "")),
                str(p.get("arrival_time", "")),
                str(p.get("burst_time", "")),
                str(p.get("priority", "")),
                str(p.get("waiting_time", "")),
                str(p.get("turnaround_time", "")),
                str(p.get("response_time", "")),
                str(p.get("state", "")),
            ])
        pt = Table(proc_rows)
        pt.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#00897b")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
        ]))
        story.append(Paragraph("Process Details", styles["Heading2"]))
        story.append(pt)

    recommendation = data.get("recommendation", "")
    if recommendation:
        story.append(Spacer(1, 0.3 * inch))
        story.append(Paragraph("Adaptive Recommendation", styles["Heading2"]))
        for line in recommendation.split("\n"):
            story.append(Paragraph(line.replace("•", "&#8226;"), styles["Normal"]))

    doc.build(story)
