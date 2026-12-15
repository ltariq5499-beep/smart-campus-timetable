"""Class & Section Data Entry page for NUML Smart Campus Management System.

Flow:
1. Admin picks a Department (Computer Science, Artificial Intelligence, ...)
2. Admin picks a Semester for that department
3. Admin picks how many sections to create (1 .. max stored sections)
4. Subjects for that semester are auto-loaded from stored Fall 2026 data
5. Admin enters numeric strength (students) per section
6. Save enqueues each section into the class ledger (FIFO), which the Entered Classes page reads
"""

from __future__ import annotations

from dataclasses import replace

from PySide6.QtCore import QRegularExpression, Qt, Signal
from PySide6.QtGui import QFont, QIntValidator, QRegularExpressionValidator
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from app.components.cards import SectionCard
from app.data.dummy_data import CampusDataStore, SectionSpec
from app.data.fall_2026_data import SECTIONS_DATA
from app.theme import Palette, make_font


def _section_code_suffix(index: int) -> str:
    """Return A, B, C ... for section ordering within a semester."""
    return chr(ord("A") + index)


class ClassDataEntryPage(QWidget):
    """Semester-wise class/section data entry form driven by stored campus data."""

    back_requested = Signal()
    data_saved = Signal()

    def __init__(self, store: CampusDataStore, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.store = store

        # Derived lookup tables from stored SECTIONS_DATA
        self._departments: list[str] = []
        self._program_by_dept: dict[str, str] = {}
        self._semesters_by_dept: dict[str, list[int]] = {}
        self._subjects_by_dept_sem: dict[tuple[str, int], tuple[str, ...]] = {}
        self._max_sections_by_dept_sem: dict[tuple[str, int], int] = {}
        self._build_lookups()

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

        self.root = QVBoxLayout(container)
        self.root.setContentsMargins(28, 22, 28, 28)
        self.root.setSpacing(18)

        self._build_header()
        self._build_form_card()
        self.root.addStretch()

    # ------------------------------------------------------------------ setup
    def _build_lookups(self) -> None:
        depts: list[str] = []
        for sec in SECTIONS_DATA:
            if sec.department not in self._program_by_dept:
                self._program_by_dept[sec.department] = sec.program
                depts.append(sec.department)
            key = (sec.department, sec.semester)
            self._semesters_by_dept.setdefault(sec.department, [])
            if sec.semester not in self._semesters_by_dept[sec.department]:
                self._semesters_by_dept[sec.department].append(sec.semester)
            self._max_sections_by_dept_sem[key] = (
                self._max_sections_by_dept_sem.get(key, 0) + 1
            )
            # Union of subjects, order preserved from first-encountered section
            existing = list(self._subjects_by_dept_sem.get(key, []))
            for sub in sec.subjects:
                if sub not in existing:
                    existing.append(sub)
            self._subjects_by_dept_sem[key] = tuple(existing)
        self._departments = depts
        for semesters in self._semesters_by_dept.values():
            semesters.sort()

    # ------------------------------------------------------------------ header
    def _build_header(self) -> None:
        header = QHBoxLayout()
        t_col = QVBoxLayout()
        t_col.setSpacing(2)
        h_lbl = QLabel("Class & Section Data Entry")
        h_lbl.setFont(make_font(16, QFont.Weight.Bold))
        h_lbl.setStyleSheet(f"color: {Palette.NAVY_900}; font-size: 20px; font-weight: 700;")
        s_lbl = QLabel(
            "Select department → semester → sections. Subjects auto-load; enter numeric strength per section."
        )
        s_lbl.setWordWrap(True)
        s_lbl.setMinimumWidth(0)
        s_lbl.setStyleSheet(f"color: {Palette.TEXT_MUTED}; font-size: 12.5px;")
        t_col.addWidget(h_lbl)
        t_col.addWidget(s_lbl)
        header.addLayout(t_col)
        header.addStretch()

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
        self.root.addLayout(header)

    # ------------------------------------------------------------------ form
    def _build_form_card(self) -> None:
        self.card = SectionCard(
            title="Enter Class & Section Data",
            subtitle="Choose department & semester; subjects auto-load from Fall 2026 records.",
        )

        form = QVBoxLayout()
        form.setSpacing(14)

        # Row 1: Department
        dept_row = QHBoxLayout()
        dept_row.setSpacing(10)
        dept_lbl = QLabel("Department *")
        dept_lbl.setStyleSheet(
            f"color: {Palette.TEXT_PRIMARY}; font-size: 13px; font-weight: 600; border: none;"
        )
        self.dept_combo = QComboBox()
        self.dept_combo.addItems(self._departments)
        self.dept_combo.setMinimumWidth(260)
        dept_row.addWidget(dept_lbl)
        dept_row.addWidget(self.dept_combo)
        dept_row.addStretch()
        form.addLayout(dept_row)

        # Row 2: Semester
        sem_row = QHBoxLayout()
        sem_row.setSpacing(10)
        sem_lbl = QLabel("Semester *")
        sem_lbl.setStyleSheet(
            f"color: {Palette.TEXT_PRIMARY}; font-size: 13px; font-weight: 600; border: none;"
        )
        self.sem_combo = QComboBox()
        self.sem_combo.setMinimumWidth(180)
        sem_row.addWidget(sem_lbl)
        sem_row.addWidget(self.sem_combo)
        sem_row.addStretch()
        form.addLayout(sem_row)

        # Row 3: Number of sections
        count_row = QHBoxLayout()
        count_row.setSpacing(10)
        count_lbl = QLabel("Number of Sections *")
        count_lbl.setStyleSheet(
            f"color: {Palette.TEXT_PRIMARY}; font-size: 13px; font-weight: 600; border: none;"
        )
        self.count_combo = QComboBox()
        self.count_combo.setMinimumWidth(140)
        count_row.addWidget(count_lbl)
        count_row.addWidget(self.count_combo)
        count_row.addStretch()
        form.addLayout(count_row)

        # Auto-loaded subjects (read-only info)
        self.subjects_card = SectionCard(
            title="Subjects (Auto-loaded)",
            subtitle="Subjects for the selected semester — pulled from stored Fall 2026 data.",
        )
        self.subjects_flow = QVBoxLayout()
        self.subjects_flow.setSpacing(6)
        self.subjects_card.body_layout().addLayout(self.subjects_flow)
        self.subjects_empty = QLabel("Select a department and semester to see subjects.")
        self.subjects_empty.setStyleSheet(
            f"color: {Palette.TEXT_MUTED}; font-size: 12.5px; padding: 10px;"
        )
        self.subjects_flow.addWidget(self.subjects_empty)
        form.addWidget(self.subjects_card)

        # Per-section strength inputs (built dynamically)
        self.sections_card = SectionCard(
            title="Section Strength (Students)",
            subtitle="Enter numeric strength for each section to be created.",
        )
        self.strength_rows_layout = QVBoxLayout()
        self.strength_rows_layout.setSpacing(8)
        self.sections_card.body_layout().addLayout(self.strength_rows_layout)
        self.strength_inputs: list[QLineEdit] = []
        self.section_code_labels: list[QLabel] = []
        self.strength_placeholder = QLabel(
            "Choose semester and number of sections above to enable strength entry."
        )
        self.strength_placeholder.setStyleSheet(
            f"color: {Palette.TEXT_MUTED}; font-size: 12.5px; padding: 10px;"
        )
        self.strength_rows_layout.addWidget(self.strength_placeholder)
        form.addWidget(self.sections_card)

        # Save
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        self.save_btn = QPushButton("Save Sections")
        self.save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_btn.setFixedHeight(40)
        self.save_btn.setEnabled(False)
        self.save_btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {Palette.NAVY_900};
                color: #FFFFFF;
                border: 1px solid {Palette.BLUE_500};
                border-radius: 10px;
                padding: 0 20px;
                font-size: 13.5px;
                font-weight: 700;
            }}
            QPushButton:enabled:hover {{
                background-color: {Palette.BLUE_600};
            }}
            QPushButton:disabled {{
                background-color: #E8F0F9;
                color: {Palette.TEXT_MUTED};
                border-color: #C9D6E5;
            }}
            """
        )
        self.save_btn.clicked.connect(self._save)
        btn_row.addWidget(self.save_btn)
        btn_row.addStretch()
        form.addLayout(btn_row)

        self.card.body_layout().addLayout(form)
        self.root.addWidget(self.card)

        # Wire signals
        self.dept_combo.currentTextChanged.connect(self._on_department_changed)
        self.sem_combo.currentTextChanged.connect(self._on_semester_changed)
        self.count_combo.currentTextChanged.connect(self._on_count_changed)

        # Init first department
        self._on_department_changed(self.dept_combo.currentText())

    # ------------------------------------------------------------------ reactions
    def _on_department_changed(self, dept: str) -> None:
        self.sem_combo.blockSignals(True)
        self.sem_combo.clear()
        semesters = self._semesters_by_dept.get(dept, [])
        for s in semesters:
            self.sem_combo.addItem(f"Sem {s}", s)
        self.sem_combo.blockSignals(False)
        self._on_semester_changed(self.sem_combo.currentText())

    def _on_semester_changed(self, text: str) -> None:
        dept = self.dept_combo.currentText()
        sem = self.sem_combo.currentData()
        if sem is None:
            self._clear_subjects()
            self._clear_strength_rows()
            self.save_btn.setEnabled(False)
            return

        key = (dept, sem)
        subjects = self._subjects_by_dept_sem.get(key, ())
        max_sections = self._max_sections_by_dept_sem.get(key, 0)

        # Show subjects (auto-loaded, read-only)
        self._clear_layout(self.subjects_flow)
        if subjects:
            info = QLabel(f"{len(subjects)} subject(s) for Sem {sem}")
            info.setStyleSheet(
                f"color: {Palette.TEXT_SECONDARY}; font-size: 12px; font-weight: 600; border: none;"
            )
            self.subjects_flow.addWidget(info)
            chips_row = QHBoxLayout()
            chips_row.setSpacing(6)
            for sub in subjects:
                chip = QLabel(sub)
                chip.setStyleSheet(
                    f"""
                    QLabel {{
                        background-color: {Palette.BLUE_50};
                        color: {Palette.NAVY_800};
                        border: 1px solid {Palette.BLUE_100};
                        border-radius: 8px;
                        padding: 4px 10px;
                        font-size: 11.5px;
                        font-weight: 600;
                    }}
                    """
                )
                chips_row.addWidget(chip)
            chips_row.addStretch()
            chips_wrap = QWidget()
            chips_wrap.setLayout(chips_row)
            self.subjects_flow.addWidget(chips_wrap)
        else:
            empty = QLabel("No subjects stored for this semester.")
            empty.setStyleSheet(
                f"color: {Palette.TEXT_MUTED}; font-size: 12.5px; padding: 10px;"
            )
            self.subjects_flow.addWidget(empty)

        # Section count options: 1 .. max_sections
        self.count_combo.blockSignals(True)
        self.count_combo.clear()
        for n in range(1, max_sections + 1):
            self.count_combo.addItem(str(n), n)
        self.count_combo.blockSignals(False)
        self._on_count_changed(str(self.count_combo.currentData()))

    def _on_count_changed(self, value) -> None:
        n = self.count_combo.currentData()
        if n is None:
            self._clear_strength_rows()
            self.save_btn.setEnabled(False)
            return
        self._build_strength_rows(int(n))

    # ------------------------------------------------------------------ dynamic rows
    def _build_strength_rows(self, count: int) -> None:
        self._clear_strength_rows()
        dept = self.dept_combo.currentText()
        sem = self.sem_combo.currentData()
        program = self._program_by_dept.get(dept, "SEC")

        if count == 0:
            self.strength_rows_layout.addWidget(self.strength_placeholder)
            self.save_btn.setEnabled(False)
            return

        for i in range(count):
            row = QHBoxLayout()
            row.setSpacing(10)

            code = f"{program}-{sem}{_section_code_suffix(i)}"
            code_lbl = QLabel(code)
            code_lbl.setMinimumWidth(110)
            code_lbl.setStyleSheet(
                f"color: {Palette.NAVY_900}; font-size: 12.5px; font-weight: 700; border: none; background: {Palette.BLUE_50}; padding: 6px 10px; border-radius: 8px;"
            )

            strength_edit = QLineEdit()
            strength_edit.setPlaceholderText("Strength")
            strength_edit.setValidator(QIntValidator(1, 9999))
            strength_edit.setFixedWidth(150)
            strength_edit.setStyleSheet(
                f"""
                QLineEdit {{
                    background-color: {Palette.SURFACE};
                    border: 1px solid {Palette.BORDER};
                    border-radius: 9px;
                    padding: 8px 12px;
                    font-size: 13px;
                    color: {Palette.TEXT_PRIMARY};
                }}
                QLineEdit:focus {{
                    border: 1.5px solid {Palette.BLUE_600};
                }}
                """
            )

            note_lbl = QLabel("students")
            note_lbl.setStyleSheet(
                f"color: {Palette.TEXT_MUTED}; font-size: 12px; border: none;"
            )

            row.addWidget(code_lbl)
            row.addWidget(strength_edit)
            row.addWidget(note_lbl)
            row.addStretch()

            wrap = QWidget()
            wrap.setLayout(row)
            wrap.setStyleSheet(
                f"""
                QWidget {{
                    background-color: {Palette.SURFACE_ALT};
                    border: 1px solid {Palette.BORDER_LIGHT};
                    border-radius: 10px;
                }}
                """
            )
            container = QWidget()
            cl = QHBoxLayout(container)
            cl.setContentsMargins(0, 0, 0, 0)
            cl.addWidget(wrap)
            self.strength_rows_layout.addWidget(container)

            self.section_code_labels.append(code_lbl)
            self.strength_inputs.append(strength_edit)

        self.save_btn.setEnabled(True)

    def _clear_strength_rows(self) -> None:
        self._clear_layout(self.strength_rows_layout)
        self.strength_inputs.clear()
        self.section_code_labels.clear()
        self.save_btn.setEnabled(False)

    def _clear_subjects(self) -> None:
        self._clear_layout(self.subjects_flow)
        self.subjects_flow.addWidget(self.subjects_empty)

    @staticmethod
    def _clear_layout(layout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.hide()
                widget.setParent(None)
                widget.deleteLater()
            elif item.layout() is not None:
                ClassDataEntryPage._clear_layout(item.layout())

    # ------------------------------------------------------------------ save
    def _save(self) -> None:
        dept = self.dept_combo.currentText()
        sem = self.sem_combo.currentData()
        program = self._program_by_dept.get(dept, "SEC")
        subjects = self._subjects_by_dept_sem.get((dept, sem), ())

        errors: list[str] = []
        specs: list[SectionSpec] = []
        for idx, edit in enumerate(self.strength_inputs):
            text = edit.text().strip()
            if not text:
                errors.append(f"Section {idx + 1}: strength is required")
                continue
            try:
                strength = int(text)
            except ValueError:
                errors.append(f"Section {idx + 1}: enter a valid number")
                continue
            if strength < 1:
                errors.append(f"Section {idx + 1}: strength must be at least 1")
                continue
            code = f"{program}-{sem}{_section_code_suffix(idx)}"
            specs.append(
                SectionSpec(
                    code=code,
                    program=program,
                    department=dept,
                    semester=int(sem),
                    strength=strength,
                    shift="Morning",
                    subjects=subjects,
                )
            )

        if errors:
            QMessageBox.warning(
                self,
                "Validation Error",
                "Please fix the following:\n• " + "\n• ".join(errors),
            )
            return

        if not specs:
            QMessageBox.information(self, "Nothing to Save", "No sections to save.")
            return

        for spec in specs:
            self.store.add_entered_section(spec)

        self.data_saved.emit()
        QMessageBox.information(
            self,
            "Sections Saved",
            f"Saved {len(specs)} section(s) for {dept} Sem {sem}.\n"
                "Classes have been assigned automatically. Open the "
                "Timetable page to see the Monday-Friday timetable, then "
                "use Download Timetable to save it on this computer.",
        )
