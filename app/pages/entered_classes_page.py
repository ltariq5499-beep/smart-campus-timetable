"""Entered Classes page — Class Data Entry records, shown through DSA rules."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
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
from app.data.fall_2026_data import SectionSpec
from app.theme import Palette, make_font


class EnteredClassesPage(QWidget):
    """Live register of sections saved on Class Data Entry."""

    back_requested = Signal()
    data_changed = Signal()

    def __init__(self, store: CampusDataStore, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.store = store
        self._sort_mode = "code"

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
        self.root.setSpacing(16)

        self._build_header()
        self._build_rules_card()
        self._build_table_card()
        self.root.addStretch()
        self.refresh()

    def _build_header(self) -> None:
        header = QHBoxLayout()
        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title = QLabel("Entered Classes")
        title.setFont(make_font(16, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {Palette.NAVY_900}; font-size: 20px; font-weight: 700;")
        subtitle = QLabel(
            "Sections saved in Class Data Entry land here automatically. "
            "Queue, hash table, linked list, BST, trie, stack, heap, and clash graph all stay in force."
        )
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet(f"color: {Palette.TEXT_MUTED}; font-size: 12.5px;")
        title_col.addWidget(title)
        title_col.addWidget(subtitle)
        header.addLayout(title_col, stretch=1)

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
        header.addWidget(back_btn, alignment=Qt.AlignmentFlag.AlignTop)
        self.root.addLayout(header)

    def _build_rules_card(self) -> None:
        card = SectionCard(
            title="Data-structure rules on this data",
            subtitle="Each line is read from the live structure, not from a plain list.",
        )
        self.rules_layout = QVBoxLayout()
        self.rules_layout.setSpacing(6)
        card.body_layout().addLayout(self.rules_layout)
        self.root.addWidget(card)

    def _build_table_card(self) -> None:
        card = SectionCard(
            title="Saved sections",
            subtitle="Same records you entered under Class Data Entry. Search uses the trie and the hash table.",
        )

        tools = QHBoxLayout()
        tools.setSpacing(8)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search code, department, or program…")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.setFixedHeight(36)
        self.search_input.textChanged.connect(lambda _text: self.refresh())
        tools.addWidget(self.search_input, stretch=1)

        self.sort_buttons: dict[str, QPushButton] = {}
        for key, label in (
            ("code", "Code (BST)"),
            ("entry", "Entry order (List)"),
            ("strength", "Strength (Heap)"),
        ):
            btn = QPushButton(label)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setFixedHeight(36)
            btn.clicked.connect(lambda _checked=False, mode=key: self._set_sort(mode))
            self.sort_buttons[key] = btn
            tools.addWidget(btn)

        self.undo_btn = QPushButton("Undo last save")
        self.undo_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.undo_btn.setFixedHeight(36)
        self.undo_btn.clicked.connect(self._undo_last)
        tools.addWidget(self.undo_btn)
        card.body_layout().addLayout(tools)

        self.empty_label = QLabel(
            "No sections yet. Save a class in Class Data Entry and it will show up here on its own."
        )
        self.empty_label.setWordWrap(True)
        self.empty_label.setStyleSheet(
            f"color: {Palette.TEXT_MUTED}; font-size: 12.5px; padding: 8px 2px;"
        )
        card.body_layout().addWidget(self.empty_label)

        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels(
            [
                "Code",
                "Program",
                "Department",
                "Semester",
                "Strength",
                "Shift",
                "Clash group",
                "Subjects",
            ]
        )
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.table.setShowGrid(False)
        self.table.setMinimumHeight(280)
        self.table.setStyleSheet(
            f"""
            QTableWidget {{
                background-color: {Palette.SURFACE};
                border: 1px solid {Palette.BORDER_LIGHT};
                border-radius: 12px;
            }}
            QTableWidget::item {{
                padding: 8px 10px;
                border-bottom: 1px solid {Palette.BORDER_LIGHT};
                font-size: 12.5px;
                color: {Palette.TEXT_PRIMARY};
            }}
            QHeaderView::section {{
                background-color: {Palette.NAVY_900};
                color: #FFFFFF;
                border: none;
                border-bottom: 2px solid {Palette.BLUE_500};
                padding: 10px;
                font-size: 11.5px;
                font-weight: 700;
            }}
            """
        )
        header = self.table.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.Stretch)
        card.body_layout().addWidget(self.table)
        self.root.addWidget(card)
        self._paint_sort_buttons()

    def _set_sort(self, mode: str) -> None:
        self._sort_mode = mode
        self._paint_sort_buttons()
        self.refresh()

    def _paint_sort_buttons(self) -> None:
        for key, btn in self.sort_buttons.items():
            active = key == self._sort_mode
            bg = Palette.NAVY_900 if active else Palette.SURFACE
            fg = "#FFFFFF" if active else Palette.NAVY_800
            border = Palette.BLUE_500 if active else Palette.BORDER
            btn.setStyleSheet(
                f"""
                QPushButton {{
                    background-color: {bg};
                    color: {fg};
                    border: 1px solid {border};
                    border-radius: 9px;
                    padding: 0 12px;
                    font-size: 12px;
                    font-weight: 700;
                }}
                QPushButton:hover {{
                    border-color: {Palette.BLUE_400};
                }}
                """
            )
        self.undo_btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {Palette.ORANGE_50};
                color: {Palette.ORANGE_600};
                border: 1px solid #FED7AA;
                border-radius: 9px;
                padding: 0 12px;
                font-size: 12px;
                font-weight: 700;
            }}
            QPushButton:hover {{
                background-color: {Palette.ORANGE_600};
                color: #FFFFFF;
            }}
            QPushButton:disabled {{
                background-color: {Palette.SURFACE_ALT};
                color: {Palette.TEXT_MUTED};
                border-color: {Palette.BORDER};
            }}
            """
        )

    def refresh(self) -> None:
        ledger = self.store.class_ledger
        self._fill_rules()
        query = self.search_input.text().strip()
        if query:
            rows = ledger.search(query)
        elif self._sort_mode == "entry":
            rows = ledger.in_entry_order()
        elif self._sort_mode == "strength":
            rows = ledger.in_strength_order()
        else:
            rows = ledger.in_code_order()
        self._fill_table(rows)
        self.undo_btn.setEnabled(not ledger.undo_stack.is_empty())
        stack_size = len(ledger.undo_stack)
        self.undo_btn.setText(f"Undo last save (Stack: {stack_size})")

    def _fill_rules(self) -> None:
        ledger = self.store.class_ledger
        while self.rules_layout.count():
            item = self.rules_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.hide()
                widget.setParent(None)
                widget.deleteLater()

        if len(ledger) == 0:
            lines = [
                "Waiting for Class Data Entry. A save is enqueued, then dequeued FIFO into the register.",
                "Hash table, linked list, BST, trie, heap, stack, and clash graph are empty.",
            ]
        else:
            head = ledger.order.head.data.code if ledger.order.head is not None else "—"
            tail = ledger.order.tail.data.code if ledger.order.tail is not None else "—"
            smallest = ledger.smallest_section()
            smallest_text = (
                f"{smallest.code} ({smallest.strength} students)" if smallest is not None else "—"
            )
            top = ledger.undo_stack.peek()
            top_text = f"{top.action} {top.current.code}"
            latest = ledger.history.tail.data.code if ledger.history.tail is not None else "—"
            lines = [
                f"Queue: intake is empty ({ledger.processed_fifo} save(s) already dequeued FIFO).",
                f"Hash table: {len(ledger.by_code)} unique section code(s). Saving the same code updates that key.",
                f"Linked list: head {head} → tail {tail} ({len(ledger.order)} nodes).",
                f"BST: {len(ledger.sorted_index)} keys, in-order by section code.",
                f"Trie: {len(ledger.search_trie)} prefix keys (code, department, program, semester).",
                f"Stack top (LIFO undo): {top_text}.",
                f"History list tail: {latest}.",
                f"Min-heap root (smallest strength): {smallest_text}.",
                f"Clash graph: {len(ledger.clash_graph)} sections, {ledger.clash_graph.edge_count()} shared-subject edges. Neighbors get different clash groups.",
            ]

        for line in lines:
            label = QLabel(line)
            label.setWordWrap(True)
            label.setStyleSheet(
                f"""
                QLabel {{
                    background-color: {Palette.BLUE_50};
                    color: {Palette.NAVY_800};
                    border: 1px solid {Palette.BLUE_100};
                    border-radius: 8px;
                    padding: 6px 10px;
                    font-size: 12px;
                }}
                """
            )
            self.rules_layout.addWidget(label)

    def _fill_table(self, rows: list[SectionSpec]) -> None:
        self.empty_label.setVisible(len(rows) == 0)
        self.table.setRowCount(len(rows))
        ledger = self.store.class_ledger
        for row_index, spec in enumerate(rows):
            group = ledger.clash_group(spec.code)
            group_text = "—" if group is None else str(group)
            values = [
                spec.code,
                spec.program,
                spec.department,
                f"Sem {spec.semester}",
                str(spec.strength),
                spec.shift,
                group_text,
                ", ".join(spec.subjects),
            ]
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(row_index, column, item)
            self.table.setRowHeight(row_index, 36)

    def _undo_last(self) -> None:
        ledger = self.store.class_ledger
        if ledger.undo_stack.is_empty():
            return
        op = ledger.undo()
        if op is None:
            return
        self.data_changed.emit()
        self.refresh()
        QMessageBox.information(
            self,
            "Last save undone",
            f"Stack pop removed the latest {op.action} of {op.current.code}.",
        )
