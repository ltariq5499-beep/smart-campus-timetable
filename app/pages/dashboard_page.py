"""Main Admin Dashboard page for NUML Smart Campus Management System."""

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QAbstractItemView,
    QButtonGroup,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.components.badges import RoomTransferChip, StatusBadge
from app.components.cards import SectionCard, StatCard
from app.data.dummy_data import CampusDataStore, ClassroomItem, RoomChangeItem, ScheduleItem
from app.icons import get_icon, get_icon_pixmap
from app.theme import Palette, make_font


class FilterPill(QPushButton):
    """Compact filter chip for tables and room grids."""

    def __init__(self, text: str, parent: QWidget | None = None) -> None:
        super().__init__(text, parent)
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(30)
        self.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {Palette.SURFACE_ALT};
                color: {Palette.TEXT_SECONDARY};
                border: 1px solid {Palette.BORDER};
                border-radius: 9px;
                padding: 0 12px;
                font-size: 12px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                border-color: {Palette.BLUE_400};
                color: {Palette.BLUE_600};
            }}
            QPushButton:checked {{
                background-color: {Palette.BLUE_600};
                color: #FFFFFF;
                border-color: {Palette.BLUE_600};
            }}
            """
        )


class ClassroomTile(QFrame):
    """Clean individual classroom availability card in NUML Blue & White."""

    clicked = Signal(str)

    def __init__(self, room: ClassroomItem, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.room = room
        is_avail = room.status == "Available"
        accent = Palette.BLUE_500 if is_avail else Palette.NAVY_900
        soft_bg = "#FFFFFF" if is_avail else "#F0F7FF"
        border = "#BAE6FD" if is_avail else "#BFD8F2"

        self.setObjectName("ClassroomTile")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(92)
        self.setMinimumWidth(0)
        self.setStyleSheet(
            f"""
            QFrame#ClassroomTile {{
                background-color: {soft_bg};
                border: 1px solid {border};
                border-left: 4px solid {accent};
                border-radius: 12px;
            }}
            QFrame#ClassroomTile:hover {{
                background-color: #FFFFFF;
                border-color: {accent};
            }}
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(5)

        top = QHBoxLayout()
        top.setSpacing(6)
        code_lbl = QLabel(room.code)
        code_lbl.setFont(make_font(11, QFont.Weight.Bold))
        code_lbl.setStyleSheet(
            f"color: {Palette.NAVY_900}; font-size: 13.5px; font-weight: 700; border: none; background: transparent;"
        )
        badge = StatusBadge(room.status)
        top.addWidget(code_lbl)
        top.addStretch()
        top.addWidget(badge)
        layout.addLayout(top)

        meta_lbl = QLabel(f"{room.building}  •  {room.capacity} seats")
        meta_lbl.setStyleSheet(
            f"color: {Palette.TEXT_SECONDARY}; font-size: 11px; border: none; background: transparent;"
        )
        layout.addWidget(meta_lbl)

        detail_text = (
            f"Free • {room.room_type}"
            if is_avail
            else (room.current_class or "Session in progress")
        )
        detail_color = Palette.BLUE_600 if is_avail else Palette.NAVY_900
        detail_lbl = QLabel(detail_text)
        detail_lbl.setStyleSheet(
            f"color: {detail_color}; font-size: 11px; font-weight: 600; border: none; background: transparent;"
        )
        layout.addWidget(detail_lbl)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.room.code)
        super().mouseReleaseEvent(event)


class RoomChangeCardRow(QFrame):
    """Clean timeline item for Recent Room Changes."""

    def __init__(self, item: RoomChangeItem, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("RoomChangeRow")
        self.setStyleSheet(
            f"""
            QFrame#RoomChangeRow {{
                background-color: {Palette.SURFACE_ALT};
                border: 1px solid {Palette.BORDER_LIGHT};
                border-radius: 12px;
            }}
            QFrame#RoomChangeRow:hover {{
                background-color: {Palette.BLUE_50};
                border-color: {Palette.BLUE_100};
            }}
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 11, 14, 11)
        layout.setSpacing(6)

        top = QHBoxLayout()
        top.setSpacing(8)
        chip = RoomTransferChip(item.previous_room, item.new_room)
        time_lbl = QLabel(item.time)
        time_lbl.setStyleSheet(
            f"color: {Palette.TEXT_MUTED}; font-size: 11px; font-weight: 600; border: none; background: transparent;"
        )
        top.addWidget(chip)
        top.addStretch()
        top.addWidget(time_lbl)
        layout.addLayout(top)

        teacher_lbl = QLabel(f"{item.teacher}  •  {item.subject}")
        teacher_lbl.setWordWrap(True)
        teacher_lbl.setMinimumWidth(0)
        teacher_lbl.setStyleSheet(
            f"color: {Palette.TEXT_PRIMARY}; font-size: 12.5px; font-weight: 600; border: none; background: transparent;"
        )
        layout.addWidget(teacher_lbl)

        reason_lbl = QLabel(f"Reason: {item.reason}")
        reason_lbl.setWordWrap(True)
        reason_lbl.setMinimumWidth(0)
        reason_lbl.setStyleSheet(
            f"color: {Palette.TEXT_MUTED}; font-size: 11px; border: none; background: transparent;"
        )
        layout.addWidget(reason_lbl)


class DashboardPage(QWidget):
    """Admin Dashboard view containing KPI cards, Today's Schedule, Classroom Availability, and Recent Room Changes."""

    navigate_to = Signal(str)

    def __init__(self, store: CampusDataStore, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.store = store
        self._search_query = ""
        self._schedule_filter = "All"
        self._room_filter = "All"
        self._wing_filter = "All Wings"

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        outer_layout.addWidget(scroll)

        container = QWidget()
        container.setObjectName("PageCanvas")
        container.setStyleSheet(f"QWidget#PageCanvas {{ background-color: {Palette.BG_CANVAS}; }}")
        scroll.setWidget(container)

        self.root = QVBoxLayout(container)
        self.root.setContentsMargins(24, 20, 24, 24)
        self.root.setSpacing(18)

        self._build_header_strip()
        self._build_kpi_row()
        self._build_middle_split()
        self._build_classroom_availability_section()

    def _build_header_strip(self) -> None:
        banner = QFrame()
        banner.setStyleSheet(
            f"""
            QFrame {{
                background-color: {Palette.SURFACE};
                border: 1px solid {Palette.BORDER};
                border-left: 5px solid {Palette.NAVY_900};
                border-radius: 14px;
            }}
            """
        )
        strip = QHBoxLayout(banner)
        strip.setContentsMargins(20, 14, 20, 14)
        strip.setSpacing(12)

        info_col = QVBoxLayout()
        info_col.setSpacing(3)
        h_lbl = QLabel("NUML Faisalabad Campus — Operations Dashboard")
        h_lbl.setWordWrap(True)
        h_lbl.setMinimumWidth(0)
        h_lbl.setFont(make_font(15, QFont.Weight.Bold))
        h_lbl.setStyleSheet(f"color: {Palette.NAVY_900}; font-size: 17px; font-weight: 700; border: none;")
        sub_lbl = QLabel(
            "Fall 2026  •  Enter classes first — timetable & room allotment start only after your entry  •  32 Rooms & 64 Faculty catalog"
        )
        sub_lbl.setWordWrap(True)
        sub_lbl.setMinimumWidth(0)
        sub_lbl.setStyleSheet(f"color: {Palette.TEXT_MUTED}; font-size: 12px; border: none;")
        info_col.addWidget(h_lbl)
        info_col.addWidget(sub_lbl)
        strip.addLayout(info_col)
        strip.addStretch()

        # Quick Action Buttons
        btn_room_change = QPushButton("  Request Room Change")
        btn_room_change.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_room_change.setFixedHeight(38)
        btn_room_change.setIcon(get_icon("room_change", Palette.NAVY_900, size=16))
        btn_room_change.setIconSize(QSize(16, 16))
        btn_room_change.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {Palette.SURFACE};
                color: {Palette.NAVY_900};
                border: 1.5px solid {Palette.NAVY_800};
                border-radius: 9px;
                padding: 0 15px;
                font-size: 12.5px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {Palette.BLUE_50};
                border-color: {Palette.BLUE_600};
                color: {Palette.BLUE_600};
            }}
            """
        )
        btn_room_change.clicked.connect(lambda: self.navigate_to.emit("room_change"))

        btn_timetable = QPushButton("  View / Generate Timetable")
        btn_timetable.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_timetable.setFixedHeight(38)
        btn_timetable.setIcon(get_icon("sparkles", "#FFFFFF", size=16))
        btn_timetable.setIconSize(QSize(16, 16))
        btn_timetable.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {Palette.NAVY_900};
                color: #FFFFFF;
                border: 1px solid {Palette.BLUE_500};
                border-radius: 9px;
                padding: 0 16px;
                font-size: 12.5px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {Palette.BLUE_600};
            }}
            """
        )
        btn_timetable.clicked.connect(lambda: self.navigate_to.emit("timetable"))

        strip.addWidget(btn_room_change)
        strip.addWidget(btn_timetable)
        self.root.addWidget(banner)

    def _build_kpi_row(self) -> None:
        kpi_grid = QHBoxLayout()
        kpi_grid.setSpacing(16)

        self.card_teachers = StatCard(
            key="teachers",
            title="Total Teachers",
            value=str(self.store.total_teachers),
            subtitle=f"{self.store.total_departments} Programs • {self.store.total_sections} Entered Sections",
            icon_name="teachers",
            accent_color=Palette.BLUE_600,
            icon_bg=Palette.BLUE_50,
            trend_text="Active Faculty",
            trend_bg=Palette.BLUE_50,
            trend_fg=Palette.BLUE_600,
        )
        self.card_classrooms = StatCard(
            key="classrooms",
            title="Total Classrooms",
            value=str(self.store.total_classrooms),
            subtitle="DLD, ENG, MS & CS",
            icon_name="classrooms",
            accent_color=Palette.NAVY_900,
            icon_bg=Palette.BLUE_50,
            trend_text="4 Wings",
            trend_bg=Palette.BLUE_50,
            trend_fg=Palette.NAVY_900,
        )
        self.card_scheduled = StatCard(
            key="timetable",
            title="Scheduled Classes",
            value=str(self.store.scheduled_classes_count),
            subtitle=f"{len(self.store.todays_schedule)} Today",
            icon_name="timetable",
            accent_color=Palette.BLUE_500,
            icon_bg=Palette.BLUE_50,
            trend_text="0 Clashes",
            trend_bg=Palette.BLUE_50,
            trend_fg=Palette.BLUE_600,
        )
        self.card_available = StatCard(
            key="classrooms_avail",
            title="Available Rooms",
            value=str(self.store.available_classrooms_count),
            subtitle="Ready for allotment",
            icon_name="check_circle",
            accent_color=Palette.NAVY_800,
            icon_bg=Palette.BLUE_50,
            trend_text="Free Now",
            trend_bg=Palette.BLUE_50,
            trend_fg=Palette.BLUE_600,
        )

        self.card_teachers.clicked.connect(lambda _: self.navigate_to.emit("teachers"))
        self.card_classrooms.clicked.connect(lambda _: self.navigate_to.emit("classrooms"))
        self.card_scheduled.clicked.connect(lambda _: self.navigate_to.emit("timetable"))
        self.card_available.clicked.connect(lambda _: self.navigate_to.emit("room_change"))

        for card in (
            self.card_teachers,
            self.card_classrooms,
            self.card_scheduled,
            self.card_available,
        ):
            kpi_grid.addWidget(card)

        self.root.addLayout(kpi_grid)

    def _build_middle_split(self) -> None:
        split = QHBoxLayout()
        split.setSpacing(18)

        # Left: Today's Schedule (63%)
        self.schedule_card = SectionCard(
            title="Today's Schedule",
            subtitle="Live lecture & lab timetable for NUML University Faisalabad",
        )
        sched_filter_wrap = QWidget()
        sched_filter_layout = QHBoxLayout(sched_filter_wrap)
        sched_filter_layout.setContentsMargins(0, 0, 0, 0)
        sched_filter_layout.setSpacing(6)

        self.sched_filter_group = QButtonGroup(self)
        self.sched_filter_group.setExclusive(True)
        for idx, label in enumerate(("All", "Ongoing", "Upcoming")):
            pill = FilterPill(label)
            if idx == 0:
                pill.setChecked(True)
            pill.clicked.connect(lambda _c=False, v=label: self._set_schedule_filter(v))
            self.sched_filter_group.addButton(pill)
            sched_filter_layout.addWidget(pill)
        self.schedule_card.add_header_widget(sched_filter_wrap)

        self.schedule_table = QTableWidget(0, 5)
        self.schedule_table.setHorizontalHeaderLabels(
            ["Teacher Name", "Subject", "Classroom", "Timing", "Status"]
        )
        self.schedule_table.verticalHeader().setVisible(False)
        self.schedule_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.schedule_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.schedule_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.schedule_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.schedule_table.setShowGrid(False)
        self.schedule_table.setAlternatingRowColors(False)
        self.schedule_table.setMinimumHeight(350)
        self.schedule_table.setStyleSheet(
            f"""
            QTableWidget {{
                background-color: {Palette.SURFACE};
                border: 1px solid {Palette.BORDER_LIGHT};
                border-radius: 12px;
                outline: none;
            }}
            QTableWidget::item {{
                padding: 8px 10px;
                border-bottom: 1px solid {Palette.BORDER_LIGHT};
                color: {Palette.TEXT_PRIMARY};
                font-size: 12.5px;
            }}
            QTableWidget::item:selected {{
                background-color: {Palette.BLUE_50};
                color: {Palette.NAVY_900};
            }}
            QHeaderView::section {{
                background-color: {Palette.NAVY_900};
                color: #FFFFFF;
                border: none;
                border-bottom: 2px solid {Palette.BLUE_500};
                padding: 10px 10px;
                font-size: 11.5px;
                font-weight: 700;
                text-align: left;
            }}
            """
        )

        header = self.schedule_table.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        header.setMinimumSectionSize(70)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.schedule_table.setColumnWidth(2, 94)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.schedule_table.setColumnWidth(3, 98)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.schedule_table.setColumnWidth(4, 112)

        self.schedule_empty_label = QLabel(
            "No classes yet. Enter sections in Class Data Entry, then generate "
            "the timetable — classes and room allotment will show here."
        )
        self.schedule_empty_label.setWordWrap(True)
        self.schedule_empty_label.setStyleSheet(
            f"color: {Palette.TEXT_MUTED}; font-size: 12.5px; padding: 10px 4px;"
        )
        self.schedule_card.body_layout().addWidget(self.schedule_empty_label)
        self.schedule_card.body_layout().addWidget(self.schedule_table)
        split.addWidget(self.schedule_card, stretch=66)

        # Right: Recent Room Changes (38%)
        self.changes_card = SectionCard(
            title="Recent Room Changes",
            subtitle="Latest lecture hall & lab reassignments",
        )
        manage_btn = QPushButton("Manage →")
        manage_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        manage_btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {Palette.BLUE_50};
                color: {Palette.BLUE_600};
                border: 1px solid {Palette.BLUE_100};
                border-radius: 8px;
                padding: 5px 11px;
                font-size: 11.5px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {Palette.BLUE_600};
                color: #FFFFFF;
            }}
            """
        )
        manage_btn.clicked.connect(lambda: self.navigate_to.emit("room_change"))
        self.changes_card.add_header_widget(manage_btn)

        self.changes_list_layout = QVBoxLayout()
        self.changes_list_layout.setSpacing(10)
        self.changes_card.body_layout().addLayout(self.changes_list_layout)
        self.changes_card.body_layout().addStretch()

        split.addWidget(self.changes_card, stretch=34)
        self.root.addLayout(split)

    def _build_classroom_availability_section(self) -> None:
        self.rooms_card = SectionCard(
            title="Classroom Availability",
            subtitle="Old DLD (1), English Dept (8), MS Dept (7) & CS Dept (16)",
        )

        room_header_right = QWidget()
        rh_layout = QHBoxLayout(room_header_right)
        rh_layout.setContentsMargins(0, 0, 0, 0)
        rh_layout.setSpacing(8)

        # Legend
        avail_dot = QLabel("● Available")
        avail_dot.setStyleSheet(f"color: {Palette.BLUE_600}; font-size: 11.5px; font-weight: 600;")
        occ_dot = QLabel("● Occupied")
        occ_dot.setStyleSheet(f"color: {Palette.NAVY_900}; font-size: 11.5px; font-weight: 600;")
        rh_layout.addWidget(avail_dot)
        rh_layout.addWidget(occ_dot)
        rh_layout.addSpacing(8)

        self.room_filter_group = QButtonGroup(self)
        self.room_filter_group.setExclusive(True)
        for idx, label in enumerate(("All", "Available", "Occupied")):
            pill = FilterPill(label)
            if idx == 0:
                pill.setChecked(True)
            pill.clicked.connect(lambda _c=False, v=label: self._set_room_filter(v))
            self.room_filter_group.addButton(pill)
            rh_layout.addWidget(pill)

        self.rooms_card.add_header_widget(room_header_right)

        wing_row = QHBoxLayout()
        wing_row.setSpacing(8)
        self.wing_filter_group = QButtonGroup(self)
        self.wing_filter_group.setExclusive(True)
        for idx, wing in enumerate(("All Wings", "Old DLD", "English Dept", "MS Dept", "CS Dept")):
            w_pill = FilterPill(wing)
            if idx == 0:
                w_pill.setChecked(True)
            w_pill.clicked.connect(lambda _c=False, w=wing: self._set_wing_filter(w))
            self.wing_filter_group.addButton(w_pill)
            wing_row.addWidget(w_pill)
        wing_row.addStretch()
        self.rooms_card.body_layout().addLayout(wing_row)

        self.rooms_grid = QGridLayout()
        self.rooms_grid.setSpacing(12)
        self.rooms_card.body_layout().addLayout(self.rooms_grid)

        self.root.addWidget(self.rooms_card)

    def _set_schedule_filter(self, value: str) -> None:
        self._schedule_filter = value
        self._populate_schedule_table()

    def _set_room_filter(self, value: str) -> None:
        self._room_filter = value
        self._populate_rooms_grid()

    def _set_wing_filter(self, value: str) -> None:
        self._wing_filter = value
        self._populate_rooms_grid()

    def apply_search(self, query: str) -> None:
        self._search_query = query.strip().lower()
        self._populate_schedule_table()
        self._populate_rooms_grid()
        self._populate_recent_changes()

    def refresh_data(self) -> None:
        """Reload KPI cards, schedule table, recent room changes, and classroom tiles."""
        avail = self.store.available_classrooms_count
        total = self.store.total_classrooms
        pct = int(round((avail / total) * 100)) if total else 0

        self.card_teachers.set_value(
            str(self.store.total_teachers),
            f"{self.store.total_departments} Programs • {self.store.total_sections} Entered Sections",
        )
        self.card_classrooms.set_value(str(total), "DLD, ENG, MS & CS")
        self.card_scheduled.set_value(
            str(self.store.scheduled_classes_count),
            f"{len(self.store.todays_schedule)} Today",
        )
        self.card_available.set_value(str(avail), f"{pct}% Free Now")

        self._populate_schedule_table()
        self._populate_recent_changes()
        self._populate_rooms_grid()

    def _populate_schedule_table(self) -> None:
        q = self._search_query
        rows: list[ScheduleItem] = []
        for item in self.store.todays_schedule:
            if self._schedule_filter != "All" and item.status != self._schedule_filter:
                continue
            if q and not (
                q in item.teacher.lower()
                or q in item.subject.lower()
                or q in item.section.lower()
                or q in item.classroom.lower()
                or q in item.department.lower()
            ):
                continue
            rows.append(item)

        self.schedule_table.setUpdatesEnabled(False)
        self.schedule_table.clearContents()
        self.schedule_table.setRowCount(0)
        self.schedule_empty_label.setVisible(len(rows) == 0)
        display_rows = rows[:40]
        self.schedule_table.setRowCount(len(display_rows))
        for r, item in enumerate(display_rows):
            self.schedule_table.setRowHeight(r, 72)

            teacher_cell = self._two_line_cell(item.teacher, item.department, bold=True)
            subject_cell = self._two_line_cell(item.subject, f"Section: {item.section}", bold=False)

            room_wrap = QWidget()
            room_wrap.setMinimumWidth(0)
            room_wrap.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
            room_wrap.setStyleSheet("background: transparent;")
            room_lay = QHBoxLayout(room_wrap)
            room_lay.setContentsMargins(6, 0, 6, 0)
            room_pill = QLabel(item.classroom)
            room_pill.setStyleSheet(
                f"""
                QLabel {{
                    background-color: {Palette.BLUE_50};
                    color: {Palette.NAVY_800};
                    border: 1px solid {Palette.BLUE_100};
                    border-radius: 7px;
                    padding: 3px 8px;
                    font-size: 11px;
                    font-weight: 700;
                }}
                """
            )
            room_lay.addWidget(room_pill)
            room_lay.addStretch()

            time_item = QTableWidgetItem(item.timing.replace(" - ", "\n"))
            time_item.setForeground(QColor(Palette.TEXT_SECONDARY))
            time_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            status_wrap = QWidget()
            status_wrap.setMinimumWidth(0)
            status_wrap.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
            status_wrap.setStyleSheet("background: transparent;")
            status_lay = QHBoxLayout(status_wrap)
            status_lay.setContentsMargins(4, 0, 4, 0)
            status_lay.addWidget(StatusBadge(item.status))
            status_lay.addStretch()

            self.schedule_table.setCellWidget(r, 0, teacher_cell)
            self.schedule_table.setCellWidget(r, 1, subject_cell)
            self.schedule_table.setCellWidget(r, 2, room_wrap)
            self.schedule_table.setItem(r, 3, time_item)
            self.schedule_table.setCellWidget(r, 4, status_wrap)
        self.schedule_table.setUpdatesEnabled(True)

    @staticmethod
    def _two_line_cell(primary: str, secondary: str, bold: bool = False) -> QWidget:
        w = QWidget()
        w.setMinimumWidth(0)
        w.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        w.setStyleSheet("background: transparent;")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(8, 5, 8, 5)
        lay.setSpacing(1)
        p_lbl = QLabel(primary)
        p_lbl.setMinimumWidth(0)
        p_lbl.setWordWrap(True)
        weight = "600" if bold else "500"
        p_lbl.setStyleSheet(
            f"color: {Palette.TEXT_PRIMARY}; font-size: 12px; font-weight: {weight}; background: transparent;"
        )
        s_lbl = QLabel(secondary)
        s_lbl.setMinimumWidth(0)
        s_lbl.setStyleSheet(
            f"color: {Palette.TEXT_MUTED}; font-size: 10.5px; background: transparent;"
        )
        lay.addWidget(p_lbl)
        lay.addWidget(s_lbl)
        return w

    def _populate_recent_changes(self) -> None:
        self._clear_layout(self.changes_list_layout)
        q = self._search_query
        items = [
            c
            for c in self.store.recent_room_changes
            if not q
            or q in c.previous_room.lower()
            or q in c.new_room.lower()
            or q in c.teacher.lower()
            or q in c.subject.lower()
        ]
        if not items:
            empty = QLabel("No room changes yet." if not q else "No matching room changes found.")
            empty.setStyleSheet(f"color: {Palette.TEXT_MUTED}; font-size: 12.5px; padding: 14px;")
            self.changes_list_layout.addWidget(empty)
            return

        for change in items[:4]:
            self.changes_list_layout.addWidget(RoomChangeCardRow(change))

    def _populate_rooms_grid(self) -> None:
        self._clear_layout(self.rooms_grid)
        q = self._search_query
        rooms = [
            r
            for r in self.store.classrooms
            if (self._room_filter == "All" or r.status == self._room_filter)
            and (self._wing_filter == "All Wings" or r.building == self._wing_filter)
            and (
                not q
                or q in r.code.lower()
                or q in r.building.lower()
                or q in r.room_type.lower()
                or q in r.current_class.lower()
            )
        ]

        if not rooms:
            empty = QLabel("No classrooms match the current filter.")
            empty.setStyleSheet(f"color: {Palette.TEXT_MUTED}; font-size: 13px; padding: 16px;")
            self.rooms_grid.addWidget(empty, 0, 0)
            return

        cols = 4
        for idx, room in enumerate(rooms):
            tile = ClassroomTile(room)
            tile.clicked.connect(lambda _code: self.navigate_to.emit("room_change"))
            self.rooms_grid.addWidget(tile, idx // cols, idx % cols)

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
                DashboardPage._clear_layout(item.layout())
