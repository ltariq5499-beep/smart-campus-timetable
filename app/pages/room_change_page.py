"""Dedicated Room Change page powered by Queue (FIFO), Stack (LIFO), Doubly Linked List & Hash Table."""

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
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

from app.components.badges import RoomTransferChip
from app.components.cards import SectionCard
from app.data.dummy_data import CampusDataStore
from app.icons import get_icon
from app.theme import Palette, make_font


class RoomChangePage(QWidget):
    """Manage classroom reassignments using FIFO Queue, LIFO Stack Undo, and Doubly Linked List."""

    back_requested = Signal()
    data_updated = Signal()

    def __init__(self, store: CampusDataStore, parent: QWidget | None = None) -> None:
        super().__init__(parent)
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

        root = QVBoxLayout(container)
        root.setContentsMargins(24, 20, 24, 24)
        root.setSpacing(18)

        # Header
        header = QHBoxLayout()
        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        h_lbl = QLabel("Room Change Management")
        h_lbl.setFont(make_font(16, QFont.Weight.Bold))
        h_lbl.setStyleSheet(f"color: {Palette.NAVY_900}; font-size: 20px; font-weight: 700;")
        sub_lbl = QLabel(
            "Powered by FIFO Request Queue, LIFO Undo Stack, Doubly Linked List History & O(1) Hash Table."
        )
        sub_lbl.setStyleSheet(f"color: {Palette.TEXT_MUTED}; font-size: 12.5px;")
        title_col.addWidget(h_lbl)
        title_col.addWidget(sub_lbl)
        header.addLayout(title_col)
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
        root.addLayout(header)

        # Split Form + Right Queue & Log
        split = QHBoxLayout()
        split.setSpacing(18)

        form_card = SectionCard(
            title="Assign / Enqueue Room Change",
            subtitle="Apply immediately (Stack Push) or queue for FIFO processing",
        )

        self.teacher_combo = QComboBox()
        self.teacher_combo.addItems([t[0] for t in self.store.teachers_bst.inorder()])

        self.subject_input = QLineEdit()
        self.subject_input.setPlaceholderText("e.g. Data Structures (BSCS-3A)")

        self.prev_room_combo = QComboBox()
        self.new_room_combo = QComboBox()
        self.reason_input = QLineEdit()
        self.reason_input.setPlaceholderText("e.g. Projector maintenance / Extra seating needed")

        for lbl_text, widget in (
            ("Teacher", self.teacher_combo),
            ("Subject & Section", self.subject_input),
            ("Previous Room", self.prev_room_combo),
            ("New Available Room", self.new_room_combo),
            ("Reason for Change", self.reason_input),
        ):
            lbl = QLabel(lbl_text)
            lbl.setStyleSheet(f"color: {Palette.TEXT_SECONDARY}; font-size: 12px; font-weight: 600;")
            form_card.body_layout().addWidget(lbl)
            form_card.body_layout().addWidget(widget)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        submit_btn = QPushButton("  Apply Now")
        submit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        submit_btn.setFixedHeight(42)
        submit_btn.setIcon(get_icon("room_change", "#FFFFFF", size=16))
        submit_btn.setIconSize(QSize(16, 16))
        submit_btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {Palette.BLUE_600};
                color: #FFFFFF;
                border: none;
                border-radius: 10px;
                padding: 0 14px;
                font-size: 12.5px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: #1D4ED8;
            }}
            """
        )
        submit_btn.clicked.connect(self._submit_change)

        enqueue_btn = QPushButton("Add to Queue (FIFO)")
        enqueue_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        enqueue_btn.setFixedHeight(42)
        enqueue_btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {Palette.BLUE_50};
                color: {Palette.BLUE_600};
                border: 1px solid {Palette.BLUE_100};
                border-radius: 10px;
                padding: 0 14px;
                font-size: 12.5px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {Palette.BLUE_100};
            }}
            """
        )
        enqueue_btn.clicked.connect(self._enqueue_change)

        btn_row.addWidget(submit_btn, stretch=1)
        btn_row.addWidget(enqueue_btn, stretch=1)
        form_card.body_layout().addSpacing(6)
        form_card.body_layout().addLayout(btn_row)
        form_card.body_layout().addStretch()
        split.addWidget(form_card, stretch=40)

        # Right Column: FIFO Queue Card + Doubly Linked List Activity Log
        right_col = QVBoxLayout()
        right_col.setSpacing(16)

        # FIFO Pending Queue Card
        self.queue_card = SectionCard(
            title="Pending Requests Queue (FIFO)",
            subtitle="Strict First-In, First-Out processing order",
        )
        self.process_queue_btn = QPushButton("Process Next (Dequeue FIFO)")
        self.process_queue_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.process_queue_btn.setFixedHeight(32)
        self.process_queue_btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {Palette.GREEN_50};
                color: {Palette.GREEN_600};
                border: 1px solid #A7F3D0;
                border-radius: 8px;
                padding: 0 12px;
                font-size: 11.5px;
                font-weight: 700;
            }}
            QPushButton:hover {{
                background-color: {Palette.GREEN_600};
                color: #FFFFFF;
            }}
            QPushButton:disabled {{
                background-color: {Palette.SURFACE_ALT};
                color: {Palette.TEXT_LIGHT};
                border-color: {Palette.BORDER};
            }}
            """
        )
        self.process_queue_btn.clicked.connect(self._process_fifo)
        self.queue_card.add_header_widget(self.process_queue_btn)

        self.queue_list_layout = QVBoxLayout()
        self.queue_list_layout.setSpacing(8)
        self.queue_card.body_layout().addLayout(self.queue_list_layout)
        right_col.addWidget(self.queue_card)

        # Doubly Linked List Log + LIFO Stack Undo Button
        log_card = SectionCard(
            title="Room Change Activity Log",
            subtitle="Doubly Linked List history • Reversible via LIFO Undo Stack",
        )
        self.undo_btn = QPushButton("Undo Last (Stack POP)")
        self.undo_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.undo_btn.setFixedHeight(32)
        self.undo_btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {Palette.ORANGE_50};
                color: {Palette.ORANGE_600};
                border: 1px solid #FED7AA;
                border-radius: 8px;
                padding: 0 12px;
                font-size: 11.5px;
                font-weight: 700;
            }}
            QPushButton:hover {{
                background-color: {Palette.ORANGE_600};
                color: #FFFFFF;
            }}
            QPushButton:disabled {{
                background-color: {Palette.SURFACE_ALT};
                color: {Palette.TEXT_LIGHT};
                border-color: {Palette.BORDER};
            }}
            """
        )
        self.undo_btn.clicked.connect(self._undo_last)
        log_card.add_header_widget(self.undo_btn)

        self.log_table = QTableWidget(0, 4)
        self.log_table.setHorizontalHeaderLabels(["Transfer", "Teacher", "Reason", "Time"])
        self.log_table.verticalHeader().setVisible(False)
        self.log_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.log_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.log_table.setShowGrid(False)
        self.log_table.setMinimumHeight(250)
        self.log_table.setStyleSheet(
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
            }}
            QHeaderView::section {{
                background-color: {Palette.NAVY_900};
                color: #FFFFFF;
                border: none;
                border-bottom: 2px solid {Palette.BLUE_500};
                padding: 10px;
                font-size: 11.5px;
                font-weight: 700;
                text-align: left;
            }}
            """
        )
        hdr = self.log_table.horizontalHeader()
        hdr.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.log_table.setColumnWidth(0, 186)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.log_table.setColumnWidth(3, 84)
        log_card.body_layout().addWidget(self.log_table)

        right_col.addWidget(log_card)
        split.addLayout(right_col, stretch=60)
        root.addLayout(split)
        root.addStretch()

        self.refresh_data()

    def refresh_data(self) -> None:
        self.prev_room_combo.clear()
        self.new_room_combo.clear()
        first_occupied_idx = 0
        for idx, room in enumerate(self.store.classrooms):
            self.prev_room_combo.addItem(room.code)
            if room.status == "Occupied" and first_occupied_idx == 0:
                first_occupied_idx = idx
            if room.status == "Available":
                self.new_room_combo.addItem(f"{room.code} ({room.room_type}, {room.capacity} seats)", room.code)
        self.prev_room_combo.setCurrentIndex(first_occupied_idx)

        if self.new_room_combo.count() == 0:
            self.new_room_combo.addItem("No free rooms available", "")

        # Refresh FIFO Queue view
        self._clear_layout(self.queue_list_layout)
        q_len = len(self.store.room_change_queue)
        self.process_queue_btn.setEnabled(q_len > 0)
        self.process_queue_btn.setText(f"Process Next (FIFO: {q_len})")

        if q_len == 0:
            empty_q = QLabel("Queue is empty — no pending room change requests.")
            empty_q.setStyleSheet(f"color: {Palette.TEXT_MUTED}; font-size: 12px; padding: 6px 2px;")
            self.queue_list_layout.addWidget(empty_q)
        else:
            for pos, req in enumerate(self.store.room_change_queue, start=1):
                row_f = QFrame()
                row_f.setStyleSheet(
                    f"background-color: {Palette.SURFACE_ALT}; border: 1px solid {Palette.BORDER_LIGHT}; border-radius: 10px;"
                )
                rl = QHBoxLayout(row_f)
                rl.setContentsMargins(12, 8, 12, 8)
                rl.setSpacing(10)

                tag = "FRONT" if pos == 1 else f"#{pos}"
                tag_lbl = QLabel(tag)
                tag_lbl.setStyleSheet(
                    f"background-color: {Palette.BLUE_50}; color: {Palette.BLUE_600}; border-radius: 6px; padding: 2px 7px; font-size: 10px; font-weight: 700;"
                )
                rl.addWidget(tag_lbl)
                rl.addWidget(RoomTransferChip(req.previous_room, req.new_room))
                info = QLabel(f"{req.teacher} • {req.subject}")
                info.setStyleSheet(f"color: {Palette.TEXT_PRIMARY}; font-size: 12px; font-weight: 600;")
                rl.addWidget(info, stretch=1)
                self.queue_list_layout.addWidget(row_f)

        # Refresh Undo Stack button
        stack_len = len(self.store.undo_stack)
        self.undo_btn.setEnabled(stack_len > 0)
        self.undo_btn.setText(f"Undo Last (Stack: {stack_len})")

        # Refresh Doubly Linked List Log Table
        items = self.store.recent_room_changes
        self.log_table.clearContents()
        self.log_table.setRowCount(0)
        self.log_table.setRowCount(len(items))
        for r, item in enumerate(items):
            self.log_table.setRowHeight(r, 52)
            chip_wrap = QWidget()
            cl = QHBoxLayout(chip_wrap)
            cl.setContentsMargins(6, 0, 6, 0)
            cl.addWidget(RoomTransferChip(item.previous_room, item.new_room))
            self.log_table.setCellWidget(r, 0, chip_wrap)
            self.log_table.setItem(r, 1, QTableWidgetItem(f"{item.teacher}\n{item.subject}"))
            self.log_table.setItem(r, 2, QTableWidgetItem(item.reason))
            self.log_table.setItem(r, 3, QTableWidgetItem(item.time))

    def _validated_inputs(self) -> tuple[str, str, str, str, str] | None:
        prev_room = self.prev_room_combo.currentText()
        new_room = self.new_room_combo.currentData()
        if not new_room or prev_room == new_room:
            QMessageBox.information(
                self,
                "Select Different Room",
                "Please select a different available destination classroom.",
            )
            return None
        teacher = self.teacher_combo.currentText()
        subject = self.subject_input.text().strip() or "Scheduled Lecture"
        reason = self.reason_input.text().strip() or "Administrative room adjustment"
        return prev_room, new_room, teacher, subject, reason

    def _submit_change(self) -> None:
        vals = self._validated_inputs()
        if vals is None:
            return
        prev_room, new_room, teacher, subject, reason = vals
        self.store.add_room_change(prev_room, new_room, teacher, subject, reason)
        self.subject_input.clear()
        self.reason_input.clear()
        self.refresh_data()
        self.data_updated.emit()

    def _enqueue_change(self) -> None:
        vals = self._validated_inputs()
        if vals is None:
            return
        prev_room, new_room, teacher, subject, reason = vals
        self.store.enqueue_room_change(prev_room, new_room, teacher, subject, reason)
        self.subject_input.clear()
        self.reason_input.clear()
        self.refresh_data()

    def _process_fifo(self) -> None:
        processed = self.store.process_next_queued_room_change()
        if processed is not None:
            self.refresh_data()
            self.data_updated.emit()

    def _undo_last(self) -> None:
        reverted = self.store.undo_last_room_change()
        if reverted is not None:
            self.refresh_data()
            self.data_updated.emit()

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
                RoomChangePage._clear_layout(item.layout())
