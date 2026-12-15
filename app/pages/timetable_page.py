"""Dedicated Timetable Generator & Viewer page powered by DSA Scheduler."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QStandardPaths, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.components.cards import SectionCard
from app.data.dummy_data import CampusDataStore
from app.data.fall_2026_data import FACULTY_DATA
from app.dsa.scheduler import DAYS, FREE_DAYS_REQUIRED, TIME_SLOTS, ScheduledSlot
from app.icons import get_icon
from app.timetable_export import export_timetable_csv, export_timetable_pdf
from app.theme import Palette, make_font


class TimetableGeneratorPage(QWidget):
    """Interactive DSA-backed Timetable Generator & Clash-Free Viewer."""

    back_requested = Signal()
    data_updated = Signal()

    def __init__(self, store: CampusDataStore, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.store = store

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        outer.addWidget(scroll)

        container = QWidget()
        container.setObjectName("PageCanvas")
        container.setStyleSheet(f"QWidget#PageCanvas {{ background-color: {Palette.BG_CANVAS}; }}")
        scroll.setWidget(container)

        root = QVBoxLayout(container)
        root.setContentsMargins(28, 22, 28, 28)
        root.setSpacing(18)

        # Header
        header = QHBoxLayout()
        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        h_lbl = QLabel("Fall 2026 Timetable Generator")
        h_lbl.setFont(make_font(16, QFont.Weight.Bold))
        h_lbl.setStyleSheet(f"color: {Palette.NAVY_900}; font-size: 20px; font-weight: 700;")
        sub_lbl = QLabel(
            "DSA Engine: ConflictGraph (Welsh-Powell) + MinHeap Best-Fit Rooms + HashTable Clash Matrix + Stack Repair."
        )
        sub_lbl.setWordWrap(True)
        sub_lbl.setMinimumWidth(0)
        sub_lbl.setStyleSheet(f"color: {Palette.TEXT_MUTED}; font-size: 12.5px;")
        title_col.addWidget(h_lbl)
        title_col.addWidget(sub_lbl)
        header.addLayout(title_col)
        header.addStretch()

        export_btn = QPushButton("Download Timetable")
        export_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        export_btn.setFixedHeight(36)
        export_btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {Palette.BLUE_600};
                color: #FFFFFF;
                border: 1px solid {Palette.BLUE_600};
                border-radius: 9px;
                padding: 0 14px;
                font-size: 12.5px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {Palette.BLUE_50};
            }}
            """
        )
        export_btn.clicked.connect(self._download_timetable)
        header.addWidget(export_btn)

        back_btn = QPushButton("← Back to Dashboard")
        back_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        back_btn.setFixedHeight(36)
        back_btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {Palette.SURFACE};
                color: {Palette.NAVY_800};
                border: 1px solid {Palette.BORDER};
                border-radius: 9px;
                padding: 0 14px;
                font-size: 12.5px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {Palette.BLUE_50};
                border-color: {Palette.BLUE_400};
            }}
            """
        )
        back_btn.clicked.connect(self.back_requested.emit)
        header.addWidget(back_btn)
        root.addLayout(header)

        # Configuration Card
        config_card = SectionCard(
            title="Schedule Parameters & View Filter",
            subtitle="Only sections you entered are scheduled. Faculty (64) and classrooms (32) are catalog lists.",
        )
        controls = QHBoxLayout()
        controls.setSpacing(14)

        self.view_mode_combo = QComboBox()
        self.view_mode_combo.addItems(["By Section (entered only)", "By Teacher (64)", "By Classroom (32)"])

        self.dept_combo = QComboBox()
        self.dept_combo.addItems([
            "All Programs",
            "Computer Science",
            "Artificial Intelligence",
            "Software Engineering",
            "Information Technology",
        ])

        self.entity_combo = QComboBox()
        self.entity_combo.setMinimumWidth(220)

        for label_text, combo in (
            ("View Mode", self.view_mode_combo),
            ("Program Filter", self.dept_combo),
            ("Target Entity", self.entity_combo),
        ):
            col = QVBoxLayout()
            col.setSpacing(5)
            lbl = QLabel(label_text)
            lbl.setStyleSheet(f"color: {Palette.TEXT_SECONDARY}; font-size: 12px; font-weight: 600;")
            col.addWidget(lbl)
            col.addWidget(combo)
            controls.addLayout(col)

        gen_btn = QPushButton("  Auto-Assign Classes & Generate Timetable")
        gen_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        gen_btn.setFixedHeight(40)
        gen_btn.setIcon(get_icon("sparkles", "#FFFFFF", size=16))
        gen_btn.setIconSize(QSize(16, 16))
        gen_btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {Palette.BLUE_600};
                color: #FFFFFF;
                border: none;
                border-radius: 10px;
                padding: 0 18px;
                font-size: 13px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: #1D4ED8;
            }}
            """
        )
        gen_btn.clicked.connect(self._regenerate_timetable)
        controls.addWidget(gen_btn, alignment=Qt.AlignmentFlag.AlignBottom)

        config_card.body_layout().addLayout(controls)

        checks_row = QHBoxLayout()
        checks_row.setSpacing(18)
        self.cb_no_b2b = QCheckBox("Avoid teacher back-to-back clashes")
        self.cb_prefer_wing = QCheckBox("Prefer CS / DLD wing for computing courses")
        self.cb_friday_prayer = QCheckBox("Reserve Friday 01:00 PM prayer break")
        for cb in (self.cb_no_b2b, self.cb_prefer_wing, self.cb_friday_prayer):
            cb.setChecked(True)
            cb.setStyleSheet(f"color: {Palette.TEXT_SECONDARY}; font-size: 12.5px;")
            checks_row.addWidget(cb)
        checks_row.addStretch()
        config_card.body_layout().addLayout(checks_row)

        root.addWidget(config_card)

        # DSA Metrics & Verification Strip
        self.metrics_banner = QFrame()
        self.metrics_banner.setStyleSheet(
            f"""
            QFrame {{
                background-color: {Palette.SURFACE};
                border: 1px solid {Palette.BORDER};
                border-radius: 12px;
            }}
            """
        )
        m_lay = QHBoxLayout(self.metrics_banner)
        m_lay.setContentsMargins(16, 10, 16, 10)
        self.metrics_label = QLabel()
        self.metrics_label.setWordWrap(True)
        self.metrics_label.setMinimumWidth(0)
        self.metrics_label.setStyleSheet(f"color: {Palette.NAVY_900}; font-size: 12.5px; font-weight: 600; border: none;")
        m_lay.addWidget(self.metrics_label)
        root.addWidget(self.metrics_banner)

        # Weekly Timetable Grid Preview Card
        self.preview_card = SectionCard(
            title="Generated Weekly Timetable",
            subtitle="Monday-Friday x Periods 1-9, like the printed timetable. "
            "Each cell: Room, Subject, Teacher. Empty cell = Free lecture. "
            "Rule: exactly 3 randomly chosen days have 1 free lecture; the other 2 days are packed full. Use Download Timetable to save it on this computer.",
        )
        self.status_banner = QLabel()
        self.status_banner.setStyleSheet(
            f"""
            QLabel {{
                background-color: {Palette.BLUE_50};
                color: {Palette.NAVY_900};
                border: 1px solid {Palette.BLUE_400};
                border-radius: 9px;
                padding: 6px 12px;
                font-size: 12px;
                font-weight: 600;
            }}
            """
        )
        self.preview_card.add_header_widget(self.status_banner)

        self.grid_table = QTableWidget(len(DAYS), len(TIME_SLOTS) + 1)
        self.grid_table.setHorizontalHeaderLabels(
            ["Day", *[f"{i + 1}\n{t}" for i, t in enumerate(TIME_SLOTS)]]
        )
        self.grid_table.verticalHeader().setVisible(False)
        self.grid_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.grid_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.grid_table.setMinimumHeight(560)
        self.grid_table.setStyleSheet(
            f"""
            QTableWidget {{
                background-color: {Palette.SURFACE};
                border: 1px solid {Palette.BORDER};
                border-radius: 12px;
                gridline-color: {Palette.BORDER_LIGHT};
            }}
            QTableWidget::item {{
                padding: 8px;
                font-size: 11.5px;
                color: {Palette.TEXT_PRIMARY};
            }}
            QHeaderView::section {{
                background-color: {Palette.NAVY_900};
                color: #FFFFFF;
                border: none;
                padding: 10px;
                font-size: 12px;
                font-weight: 600;
            }}
            """
        )
        hdr = self.grid_table.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.grid_table.setColumnWidth(0, 104)
        for c in range(1, len(TIME_SLOTS) + 1):
            hdr.setSectionResizeMode(c, QHeaderView.ResizeMode.Stretch)
        self.preview_card.body_layout().addWidget(self.grid_table)

        root.addWidget(self.preview_card)
        root.addStretch()

        self.view_mode_combo.currentIndexChanged.connect(self._populate_entities)
        self.dept_combo.currentIndexChanged.connect(self._populate_entities)
        self.entity_combo.currentIndexChanged.connect(self._render_grid)

        self._populate_entities()
        self._update_metrics_banner()

    def _populate_entities(self) -> None:
        mode = self.view_mode_combo.currentIndex()
        dept = self.dept_combo.currentText()

        self.entity_combo.blockSignals(True)
        self.entity_combo.clear()

        if mode == 0:  # By Section
            self.dept_combo.setEnabled(True)
            items = [
                sec.code
                for sec in self.store.entered_sections
                if dept == "All Programs" or sec.department == dept
            ]
            self.entity_combo.addItems(items)
        elif mode == 1:  # By Teacher
            self.dept_combo.setEnabled(False)
            self.entity_combo.addItems(sorted(f.name for f in FACULTY_DATA))
        else:  # By Classroom
            self.dept_combo.setEnabled(False)
            self.entity_combo.addItems([rm.code for rm in self.store.classrooms_bst.inorder()])

        self.entity_combo.blockSignals(False)
        self._render_grid()

    def refresh_data(self) -> None:
        """Re-read entered sections / report (empty until she enters data)."""
        self._populate_entities()
        self._update_metrics_banner()

    def _regenerate_timetable(self) -> None:
        if self.store.total_entered_sections == 0:
            QMessageBox.information(
                self,
                "No Sections Entered Yet",
                "First enter a section in Class Data Entry. "
                "The timetable is built only from your entered classes, "
                "and rooms are assigned (Occupied) only after generation.",
            )
            return
        self.store.regenerate_timetable(
            avoid_teacher_back_to_back=self.cb_no_b2b.isChecked(),
            prefer_dept_wing=self.cb_prefer_wing.isChecked(),
            respect_friday_prayer=self.cb_friday_prayer.isChecked(),
        )
        self._populate_entities()
        self._update_metrics_banner()
        self.data_updated.emit()
        report = self.store.timetable_report
        if report is not None and len(report.unscheduled):
            names = ", ".join(
                f"{u.section_code} {u.subject}" for u in report.unscheduled
            )
            QMessageBox.warning(
                self,
                "Some Classes Could Not Fit",
                "These sessions could not fit clash-free, so they were not "
                f"assigned:\n{names}",
            )

    def _update_metrics_banner(self) -> None:
        r = self.store.timetable_report
        if r is None or r.total_sessions == 0:
            self.metrics_label.setText(
                "Status: Not generated yet   |   Enter sections first, then generate "
                "the timetable to assign rooms"
            )
            return
        validity = "VALID (0 Clashes)" if r.is_valid else "Check Constraints"
        free_txt = (
            f"Free-lecture rule: OK (exactly {FREE_DAYS_REQUIRED} random days with 1 free lecture per section)"
            if r.free_rule_satisfied
            else f"Free-lecture rule miss: {', '.join(r.free_rule_violations)}"
        )
        unsched_txt = (
            f"   |   Unscheduled: {len(r.unscheduled)} (could not fit; listed in the report)"
            if len(r.unscheduled)
            else ""
        )
        self.metrics_label.setText(
            f"Status: {validity}   |   Auto-assigned sessions: {r.scheduled_count}/{r.total_sessions}{unsched_txt}   |   "
            f"{free_txt}   |   "
            f"Clashes [Sec:{r.section_clashes} / Tchr:{r.teacher_clashes} / Room:{r.room_clashes} / Cap:{r.capacity_violations}]"
        )

    def _render_grid(self) -> None:
        """Mon-Fri rows x Period 1-9 columns, like the printed timetable.

        Cell = Room / Subject / Teacher; empty cell = Free. Labs fill all
        3 periods of their block.
        """
        entity = self.entity_combo.currentText()
        mode = self.view_mode_combo.currentIndex()

        # Build (day, period) -> entry map for the selected entity.
        grid_map: dict[tuple[int, int], ScheduledSlot] = {}
        slots_count = 0
        if entity and self.store.timetable_report is not None:
            if mode == 0:
                grid = self.store.section_timetable_grid(entity)
                for d, row in enumerate(grid):
                    for period, entry in enumerate(row):
                        if entry is not None:
                            grid_map[(d, period)] = entry
                slots_count = len(self.store.scheduler.get_section_timetable(entity))
            elif mode == 1:
                slots = self.store.scheduler.get_teacher_timetable(entity)
                slots_count = len(slots)
                for e in slots:
                    for period in range(e.slot_index, e.end_slot_index + 1):
                        grid_map[(e.day_index, period)] = e
            else:
                slots = self.store.scheduler.get_room_timetable(entity)
                slots_count = len(slots)
                for e in slots:
                    for period in range(e.slot_index, e.end_slot_index + 1):
                        grid_map[(e.day_index, period)] = e

        if not entity:
            self.status_banner.setText("●  No section entered yet — timetable is empty")
        elif self.store.timetable_report is None:
            self.status_banner.setText(
                f"●  {entity} - press Auto-Assign and classes will be assigned automatically"
            )
        elif mode == 0:
            sec_meta = next(
                (s for s in self.store.entered_sections if s.code == entity), None
            )
            extra = f"{sec_meta.department} • {sec_meta.strength} Students" if sec_meta else ""
            free_days = self.store.free_days_for_section(entity)
            chosen = {}
            if self.store.timetable_report is not None:
                chosen = (self.store.timetable_report.designated_free_periods or {}).get(entity, {})
            chosen_txt = ", ".join(
                f"{DAYS[d]} Period {p + 1}" for d, p in sorted(chosen.items())
            )
            self.status_banner.setText(
                f"●  {entity} ({extra}) • {slots_count} Weekly Sessions • "
                f"Free lecture days: {free_days}/5 (rule: exactly {FREE_DAYS_REQUIRED} random days)"
                + (f" - {chosen_txt}" if chosen_txt else "")
            )
        else:
            self.status_banner.setText(f"●  {entity} • {slots_count} Weekly Sessions")

        self.grid_table.clearContents()
        self.grid_table.setRowCount(len(DAYS))
        for d, day_name in enumerate(DAYS):
            self.grid_table.setRowHeight(d, 104)
            day_item = QTableWidgetItem(day_name)
            day_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            day_item.setFont(make_font(11, QFont.Weight.Bold))
            day_item.setBackground(QColor(Palette.NAVY_900))
            day_item.setForeground(QColor("#FFFFFF"))
            self.grid_table.setItem(d, 0, day_item)

            for period in range(len(TIME_SLOTS)):
                entry = grid_map.get((d, period))
                if entry is None:
                    if self.cb_friday_prayer.isChecked() and d == 4 and period == 5:
                        cell_text = "Prayer Break"
                    else:
                        cell_text = "Free"
                    item = QTableWidgetItem(cell_text)
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    item.setForeground(QColor(Palette.TEXT_LIGHT))
                    item.setBackground(QColor("#F1F5F9"))
                else:
                    cont = " (cont.)" if period > entry.slot_index else ""
                    if mode == 0:
                        cell_text = (
                            f"{entry.room_code}\n{entry.subject}{cont}\n{entry.teacher}"
                        )
                    elif mode == 1:
                        cell_text = (
                            f"{entry.room_code}\n{entry.subject}{cont}\n"
                            f"{entry.section_code} ({entry.strength})"
                        )
                    else:
                        cell_text = (
                            f"{entry.section_code}\n{entry.subject}{cont}\n{entry.teacher}"
                        )
                    item = QTableWidgetItem(cell_text)
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    item.setBackground(QColor("#DBEAFE" if entry.is_lab else "#EFF6FF"))
                    item.setForeground(QColor(Palette.NAVY_900))
                self.grid_table.setItem(d, period + 1, item)

    def _current_grid(self):
        """Grid (Mon-Fri x 9 periods) for the currently selected entity."""
        entity = self.entity_combo.currentText()
        mode = self.view_mode_combo.currentIndex()
        grid = [[None] * len(TIME_SLOTS) for _ in DAYS]
        if not entity or self.store.timetable_report is None:
            return entity, grid
        if mode == 0:
            return entity, self.store.section_timetable_grid(entity)
        slots = (
            self.store.scheduler.get_teacher_timetable(entity)
            if mode == 1
            else self.store.scheduler.get_room_timetable(entity)
        )
        for entry in slots:
            for period in range(entry.slot_index, entry.end_slot_index + 1):
                grid[entry.day_index][period] = entry
        return entity, grid

    def _download_timetable(self) -> None:
        """Save the generated timetable on this computer (PDF or CSV).

        The user chooses the folder and file name in the save dialog,
        which starts in the Downloads folder. Nothing is saved silently.
        """
        if self.store.timetable_report is None or self.store.timetable_report.scheduled_count == 0:
            QMessageBox.warning(
                self,
                "No Timetable Yet",
                "Enter sections and generate the timetable first, then download it.",
            )
            return
        entity, grid = self._current_grid()
        if not entity:
            QMessageBox.warning(
                self,
                "Nothing Selected",
                "Select a section first, then download its timetable.",
            )
            return
        downloads = QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.DownloadLocation
        ) or str(Path.home() / "Downloads")
        safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in entity)
        default_path = str(Path(downloads) / f"{safe_name}_timetable.pdf")
        file_path, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Download Timetable",
            default_path,
            "PDF Files (*.pdf);;CSV Files (*.csv)",
        )
        if not file_path:
            return
        path = Path(file_path)
        if path.suffix.lower() not in (".pdf", ".csv"):
            path = path.with_suffix(".csv" if "CSV" in selected_filter else ".pdf")
        if path.suffix.lower() == ".csv":
            export_timetable_csv(grid, entity, path)
        else:
            export_timetable_pdf(grid, entity, path)
        QMessageBox.information(
            self,
            "Timetable Downloaded",
            f"Timetable saved on this computer:\n{path}",
        )
