"""Download/export helpers for a generated section timetable.

Pure standard-library code (no GUI dependency) so CSV and PDF export can be
tested headless. The timetable page asks the user where to save the file
with a save dialog, then calls one of these functions.
"""

from __future__ import annotations

import csv
from pathlib import Path

from app.dsa.scheduler import DAYS, TIME_SLOTS, ScheduledSlot

Grid = list[list[ScheduledSlot | None]]


def _cell_lines(entry: ScheduledSlot | None, period: int) -> list[str]:
    if entry is None:
        return ["Free"]
    suffix = " (cont.)" if period > entry.slot_index else ""
    return [entry.room_code, f"{entry.subject}{suffix}", entry.teacher]


def export_timetable_csv(grid: Grid, section_code: str, file_path: str | Path) -> Path:
    """Save one section timetable (Mon-Fri x Period 1-9) as a CSV file."""
    path = Path(file_path)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow([f"Timetable - {section_code}"])
        writer.writerow(
            ["Day", *[f"Period {i + 1} ({t})" for i, t in enumerate(TIME_SLOTS)]]
        )
        for day_index, day_name in enumerate(DAYS):
            row = [day_name]
            for period, entry in enumerate(grid[day_index]):
                row.append(" | ".join(_cell_lines(entry, period)))
            writer.writerow(row)
    return path


def _pdf_escape(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace("(", "\\(")
        .replace(")", "\\)")
        .encode("latin-1", "replace")
        .decode("latin-1")
    )


def _wrap(text: str, width: int) -> list[str]:
    words, lines, current = text.split(), [], ""
    for word in words:
        trial = f"{current} {word}".strip()
        if len(trial) > width and current:
            lines.append(current)
            current = word
        else:
            current = trial
    if current:
        lines.append(current)
    return lines or [""]


def export_timetable_pdf(grid: Grid, section_code: str, file_path: str | Path) -> Path:
    """Save one section timetable as a landscape PDF, like the printed grid.

    Monday-Friday rows, Period 1-9 columns; each cell shows room, subject
    and teacher, and empty cells show Free.
    """
    page_w, page_h = 842, 595  # A4 landscape, points
    margin = 28
    day_col_w = 74
    col_w = (page_w - 2 * margin - day_col_w) / len(TIME_SLOTS)
    header_h = 34
    row_h = 92
    top = page_h - margin

    ops: list[str] = []

    def rect(x: float, y: float, w: float, h: float, fill: tuple[float, float, float]) -> None:
        ops.append(
            f"{fill[0]:.3f} {fill[1]:.3f} {fill[2]:.3f} rg "
            f"{x:.1f} {y:.1f} {w:.1f} {h:.1f} re f"
        )

    def text(x: float, y: float, value: str, size: int, bold: bool = False,
              color: tuple[float, float, float] = (0.05, 0.12, 0.25)) -> None:
        font = "F2" if bold else "F1"
        ops.append(
            f"BT /{font} {size} Tf {color[0]:.3f} {color[1]:.3f} {color[2]:.3f} rg "
            f"{x:.1f} {y:.1f} Td ({_pdf_escape(value)}) Tj ET"
        )

    navy = (0.02, 0.13, 0.30)
    light = (0.93, 0.96, 1.00)
    free_bg = (0.95, 0.96, 0.98)
    white = (1.0, 1.0, 1.0)

    text(margin, top - 6, f"NUML University Faisalabad - Timetable - {section_code}", 15, bold=True)
    text(margin, top - 24, "Monday-Friday, Periods 1-9. Each cell: Room, Subject, Teacher. Empty cell = Free.", 9)

    grid_top = top - 40
    # Header row
    y = grid_top - header_h
    rect(margin, y, day_col_w, header_h, navy)
    text(margin + 8, y + 14, "Day", 10, bold=True, color=white)
    for period, slot in enumerate(TIME_SLOTS):
        x = margin + day_col_w + period * col_w
        rect(x, y, col_w, header_h, navy)
        text(x + 6, y + 20, f"Period {period + 1}", 9, bold=True, color=white)
        text(x + 6, y + 8, slot, 7.5, color=white)

    # Day rows
    for day_index, day_name in enumerate(DAYS):
        y = grid_top - header_h - (day_index + 1) * row_h
        rect(margin, y, day_col_w, row_h, navy)
        text(margin + 8, y + row_h / 2 - 4, day_name, 10, bold=True, color=white)
        for period, entry in enumerate(grid[day_index]):
            x = margin + day_col_w + period * col_w
            rect(x, y, col_w, row_h, free_bg if entry is None else light)
            lines: list[str] = []
            for line in _cell_lines(entry, period):
                lines.extend(_wrap(line, 15))
            ty = y + row_h - 16
            for line in lines[:7]:
                text(x + 5, ty, line, 7.5, bold=(entry is not None and line == entry.room_code))
                ty -= 10.5

    # Grid lines
    ops.append("0.75 0.80 0.88 RG 0.6 w")
    total_w = day_col_w + len(TIME_SLOTS) * col_w
    total_h = header_h + len(DAYS) * row_h
    for i in range(len(TIME_SLOTS) + 2):
        x = margin if i == 0 else margin + day_col_w + (i - 1) * col_w
        ops.append(f"{x:.1f} {grid_top - total_h:.1f} m {x:.1f} {grid_top:.1f} l S")
    for i in range(len(DAYS) + 2):
        y = grid_top if i == 0 else grid_top - header_h - (i - 1) * row_h
        ops.append(f"{margin:.1f} {y:.1f} m {margin + total_w:.1f} {y:.1f} l S")

    content = "\n".join(ops).encode("latin-1", "replace")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {page_w} {page_h}] "
            "/Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>"
        ).encode(),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>",
        b"<< /Length " + str(len(content)).encode() + b" >>\nstream\n" + content + b"\nendstream",
    ]

    path = Path(file_path)
    with path.open("wb") as handle:
        handle.write(b"%PDF-1.4\n")
        offsets = []
        for number, obj in enumerate(objects, start=1):
            offsets.append(handle.tell())
            handle.write(f"{number} 0 obj\n".encode() + obj + b"\nendobj\n")
        xref_at = handle.tell()
        handle.write(f"xref\n0 {len(objects) + 1}\n".encode())
        handle.write(b"0000000000 65535 f \n")
        for offset in offsets:
            handle.write(f"{offset:010d} 00000 n \n".encode())
        handle.write(
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_at}\n%%EOF\n".encode()
        )
    return path
