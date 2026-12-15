"""Clean preview pages for secondary sidebar modules (Teachers, Classes & Sections, Classrooms, Settings)."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.components.badges import StatusBadge
from app.components.cards import SectionCard
from app.data.dummy_data import CampusDataStore
from app.theme import Palette, make_font


class ModulePreviewPage(QWidget):
    """Structured preview page for secondary campus modules."""

    back_requested = Signal()

    def __init__(
        self,
        module_key: str,
        store: CampusDataStore,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.module_key = module_key
        self.store = store

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        outer.addWidget(scroll)

        container = QWidget()
        container.setObjectName("PageCanvas")
        container.setStyleSheet(f"QWidget#PageCanvas {{ background-color: {Palette.BG_CANVAS}; }}")
        scroll.setWidget(container)

        self.root = QVBoxLayout(container)
        self.root.setContentsMargins(28, 22, 28, 28)
        self.root.setSpacing(18)

        titles = {
            "teachers": ("Faculty Directory (64)", "Stored NUML faculty and the subjects each teacher can teach (not assigned to classes yet)"),
            "classes": ("Classes & Sections", "Only the sections you enter in Class Data Entry show here — nothing is preloaded"),
            "classrooms": ("Campus Classrooms (32)", "All rooms stay Available until you assign them by generating the timetable"),
            "settings": ("System Settings & DSA Rules", "NUML Smart Campus Fall 2026 configuration & implemented Data Structures"),
        }
        title, subtitle = titles.get(module_key, ("Campus Module", "Module overview"))

        self._titles = titles
        header = QHBoxLayout()
        t_col = QVBoxLayout()
        t_col.setSpacing(2)
        h_lbl = QLabel(title)
        self.title_label = h_lbl
        h_lbl.setFont(make_font(16, QFont.Weight.Bold))
        h_lbl.setStyleSheet(f"color: {Palette.NAVY_900}; font-size: 20px; font-weight: 700;")
        s_lbl = QLabel(subtitle)
        self.subtitle_label = s_lbl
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

        self._build_content()
        self.root.addStretch()

    def _build_content(self) -> None:
        if self.module_key == "settings":
            card = SectionCard("Campus Portal & DSA Architecture", "Pure Python DSA Engine powering Fall 2026 Timetable Management")
            rows = [
                ("University Campus", "NUML University Faisalabad"),
                ("Stored Rooms", "32 Rooms (Old DLD: 1x50, English: 8x45, MS: 7x40, CS 1-4: 4x70, CS 5-16: 12x40)"),
                ("Catalog / Entered Data", "64 Faculty catalog • Sections show only after you enter them • Rooms Available until assigned"),
                ("Schedule & Rooms Storage", "SinglyLinkedList (head/tail pointers, O(1) append/prepend)"),
                ("Room Change History & Feed", "DoublyLinkedList (prev/next O(1) front insert/remove)"),
                ("Request & Retry Processing", "Queue (Strict FIFO using front/rear pointers & BFS)"),
                ("Backtracking & Undo History", "Stack (Strict LIFO using top pointer)"),
                ("Clash Matrix & Room Lookup", "HashTable (Separate chaining with SinglyLinkedList buckets)"),
                ("Sorted Faculty & Rooms", "BinarySearchTree (Iterative in-order traversal)"),
                ("Priority & Best-Fit Rooms", "MinHeap (MRV degree priority & minimum-waste room capacity)"),
                ("Conflict Resolution", "ConflictGraph (Adjacency List + Welsh-Powell Graph Coloring)"),
                ("Instant Prefix Autocomplete", "Trie (O(L) prefix tree across faculty, rooms, courses, sections)"),
            ]
            for label, val in rows:
                row_f = QFrame()
                row_f.setStyleSheet(
                    f"background-color: {Palette.SURFACE_ALT}; border: 1px solid {Palette.BORDER_LIGHT}; border-radius: 10px;"
                )
                rl = QHBoxLayout(row_f)
                rl.setContentsMargins(16, 12, 16, 12)
                k = QLabel(label)
                k.setStyleSheet(f"color: {Palette.TEXT_SECONDARY}; font-size: 13px; font-weight: 600; border: none; background: transparent;")
                v = QLabel(val)
                v.setStyleSheet(f"color: {Palette.NAVY_900}; font-size: 13px; font-weight: 700; border: none; background: transparent;")
                rl.addWidget(k)
                rl.addStretch()
                rl.addWidget(v)
                card.body_layout().addWidget(row_f)
            self.root.addWidget(card)
            return

        card = SectionCard(
            title="Entered Sections" if self.module_key == "classes" else "Catalog Records",
            subtitle="Backed by custom DSA collections (BST, SinglyLinkedList, HashTable)",
        )
        table = QTableWidget()
        self.table = table
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        table.setShowGrid(False)
        table.setMinimumHeight(400)
        table.setStyleSheet(
            f"""
            QTableWidget {{
                background-color: {Palette.SURFACE};
                border: 1px solid {Palette.BORDER_LIGHT};
                border-radius: 12px;
            }}
            QTableWidget::item {{
                padding: 10px 12px;
                border-bottom: 1px solid {Palette.BORDER_LIGHT};
                font-size: 13px;
            }}
            QHeaderView::section {{
                background-color: {Palette.NAVY_900};
                color: #FFFFFF;
                border: none;
                border-bottom: 2px solid {Palette.BLUE_500};
                padding: 10px 12px;
                font-size: 12px;
                font-weight: 700;
                text-align: left;
            }}
            """
        )

        self.empty_label = QLabel(
            "No sections yet. Enter a class in Class Data Entry and it will show here."
        )
        self.empty_label.setWordWrap(True)
        self.empty_label.setStyleSheet(
            f"color: {Palette.TEXT_MUTED}; font-size: 13px; padding: 14px;"
        )
        self.empty_label.setVisible(False)
        card.body_layout().addWidget(self.empty_label)
        card.body_layout().addWidget(table)
        self.root.addWidget(card)
        self.refresh()

    def refresh(self) -> None:
        """Re-read the store so entered sections / room statuses are current."""
        if self.module_key == "settings":
            return
        table = self.table
        table.clearContents()
        if self.module_key == "classes":
            count = self.store.total_entered_sections
            self.title_label.setText(f"Classes & Sections ({count} entered)")
            self.empty_label.setVisible(count == 0)
        elif self.module_key == "classrooms":
            self.empty_label.setVisible(False)
        else:
            self.empty_label.setVisible(False)
        if self.module_key == "teachers":
            data = self.store.teachers_sample
            table.setColumnCount(4)
            table.setHorizontalHeaderLabels(["Faculty Name", "Category", "Department", "Subjects Can Teach"])
            table.setRowCount(len(data))
            for r, row in enumerate(data):
                table.setRowHeight(r, 56)
                for c, val in enumerate(row):
                    item = QTableWidgetItem(val)
                    item.setToolTip(val)
                    table.setItem(r, c, item)
        elif self.module_key == "classes":
            data = self.store.sections_sample
            table.setColumnCount(4)
            table.setHorizontalHeaderLabels(["Section Code", "Department", "Semester & Strength", "Required Subjects"])
            table.setRowCount(len(data))
            for r, row in enumerate(data):
                table.setRowHeight(r, 64)
                for c, val in enumerate(row):
                    item = QTableWidgetItem(val)
                    item.setToolTip(val)
                    table.setItem(r, c, item)
        else:  # classrooms (BST sorted in-order)
            rooms = self.store.classrooms_bst.inorder()
            table.setColumnCount(5)
            table.setHorizontalHeaderLabels(["Room Code", "Block / Wing", "Type", "Capacity", "Status"])
            table.setRowCount(len(rooms))
            for r, rm in enumerate(rooms):
                table.setRowHeight(r, 48)
                table.setItem(r, 0, QTableWidgetItem(rm.code))
                table.setItem(r, 1, QTableWidgetItem(rm.building))
                table.setItem(r, 2, QTableWidgetItem(rm.room_type))
                table.setItem(r, 3, QTableWidgetItem(f"{rm.capacity} Seats"))
                wrap = QWidget()
                wl = QHBoxLayout(wrap)
                wl.setContentsMargins(8, 0, 8, 0)
                wl.addWidget(StatusBadge(rm.status))
                wl.addStretch()
                table.setCellWidget(r, 4, wrap)

        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
