"""DSA-backed campus data store for NUML University Faisalabad (Fall 2026).

Empty-start mode (what the admin asked for):
- Only reference/catalog data is loaded at startup: the 32 classrooms
  (all Available, none assigned) and the 64 faculty members she can pick
  from while entering classes.
- NO sections are preloaded, NO timetable is generated, and the FIFO
  room-change queue starts empty. Sections show only after she enters
  them in Class Data Entry; rooms become Occupied only after she
  generates/assigns the timetable from the entered sections.
"""

from dataclasses import dataclass

from app.data.fall_2026_data import (
    CLASSROOMS_SPEC,
    FACULTY_DATA,
    SectionSpec,
)
from app.dsa import (
    BinarySearchTree,
    DoublyLinkedList,
    HashTable,
    Queue,
    SinglyLinkedList,
    Stack,
    Trie,
)
from app.dsa.class_ledger import ClassEntryLedger
from app.dsa.scheduler import ScheduledSlot, TimetableReport, TimetableScheduler


@dataclass
class ScheduleItem:
    teacher: str
    department: str
    subject: str
    section: str
    classroom: str
    timing: str
    status: str  # "Ongoing", "Upcoming", "Completed"


@dataclass
class ClassroomItem:
    code: str
    building: str
    capacity: int
    room_type: str
    status: str  # "Unassigned", "Available", or "Occupied"
    current_class: str = ""


@dataclass
class RoomChangeItem:
    previous_room: str
    new_room: str
    teacher: str
    subject: str
    time: str
    reason: str


@dataclass
class RoomChangeRequest:
    previous_room: str
    new_room: str
    teacher: str
    subject: str
    reason: str


@dataclass
class RoomChangeUndoSnapshot:
    previous_room: str
    new_room: str
    prev_room_old_status: str
    prev_room_old_class: str
    new_room_old_status: str
    new_room_old_class: str
    teacher: str


@dataclass
class NotificationItem:
    title: str
    detail: str
    time_ago: str
    unread: bool = True


class CampusDataStore:
    """DSA-powered data store holding NUML Fall 2026 rooms, faculty & sections."""

    def __init__(self) -> None:
        self.total_teachers = len(FACULTY_DATA)  # 64 faculty (catalog only)
        self.total_departments = 4  # BSCS, BSAI, BSSE, BSIT

        # Scheduler starts with NO sections: nothing is scheduled until
        # the admin enters sections and generates the timetable herself.
        self.scheduler = TimetableScheduler(rooms=CLASSROOMS_SPEC, sections=[])
        self.timetable_report: TimetableReport | None = None
        self.search_trie: Trie[tuple[str, str]] = self.scheduler.search_trie

        # 1. Singly Linked List for Today's Schedule (empty until classes are assigned)
        self.todays_schedule: SinglyLinkedList[ScheduleItem] = SinglyLinkedList()

        # 2. Singly Linked List + Hash Table (O(1) lookup) + BST (sorted index) for all 32 Classrooms
        self.classrooms: SinglyLinkedList[ClassroomItem] = SinglyLinkedList()
        self.classrooms_index: HashTable[str, ClassroomItem] = HashTable(capacity=67)
        self.classrooms_bst: BinarySearchTree[str, ClassroomItem] = BinarySearchTree()
        self._load_classrooms_from_spec()

        # 3. Doubly Linked List for Recent Room Changes (empty initially)
        self.recent_room_changes: DoublyLinkedList[RoomChangeItem] = DoublyLinkedList()

        # 4. FIFO Queue for Pending Room Change Requests (empty at startup;
        # requests appear only when the admin creates them)
        self.room_change_queue: Queue[RoomChangeRequest] = Queue()

        # 5. LIFO Stack for Undo Room Changes
        self.undo_stack: Stack[RoomChangeUndoSnapshot] = Stack()

        # 6. Doubly Linked List for Notifications
        self.notifications: DoublyLinkedList[NotificationItem] = DoublyLinkedList()
        self._seed_notifications()

        # 7. Binary Search Tree for all 64 Faculty (showing subjects they can teach)
        self.teachers_bst: BinarySearchTree[str, tuple[str, str, str, str]] = BinarySearchTree()
        self._load_teachers_bst()

        # 8. User-entered semester sections (Class & Section Data Entry flow).
        # Stored only through ClassEntryLedger so every DSA rule stays in
        # force. The ledger starts EMPTY on every launch: no section is
        # shown until the admin enters it herself in this session.
        self.class_ledger = ClassEntryLedger()

    def add_entered_section(self, spec: SectionSpec) -> None:
        """Enqueue a section and commit it FIFO into the class ledger."""
        self.class_ledger.submit(spec)
        self.class_ledger.save_to_disk()

    @property
    def entered_sections(self) -> list[SectionSpec]:
        """Entry-order sections for the timetable scheduler."""
        return self.class_ledger.in_entry_order()

    @property
    def total_entered_sections(self) -> int:
        return len(self.class_ledger)

    @property
    def total_sections(self) -> int:
        """Sections that exist right now = only the ones she entered."""
        return len(self.class_ledger)

    @property
    def sections_sample(self) -> SinglyLinkedList[tuple[str, str, str, str]]:
        """Entered sections as table rows (empty until she enters data)."""
        rows: SinglyLinkedList[tuple[str, str, str, str]] = SinglyLinkedList()
        for sec in self.entered_sections:
            rows.append(
                (
                    sec.code,
                    sec.department,
                    f"Sem {sec.semester} • {sec.strength} Students",
                    ", ".join(sec.subjects),
                )
            )
        return rows

    def clear_entered_sections(self) -> None:
        """Remove all user-entered sections (fresh start for a new session)."""
        self.class_ledger.clear()
        self.class_ledger.save_to_disk()

    def _load_classrooms_from_spec(self) -> None:
        """Load the 32-room catalog; every room starts Available/unassigned."""
        for spec in CLASSROOMS_SPEC:
            room = ClassroomItem(
                code=spec.code,
                building=spec.building,
                capacity=spec.capacity,
                room_type=spec.room_type,
                status="Available",
                current_class="",
            )
            self.classrooms.append(room)
            self.classrooms_index.put(room.code, room)
            self.classrooms_bst.insert(room.code, room)

    def _load_teachers_bst(self) -> None:
        """Store all 64 faculty members and the subjects each teacher can teach."""
        self.teachers_bst = BinarySearchTree()
        for fac in FACULTY_DATA:
            self.teachers_bst.insert(
                fac.name,
                (
                    fac.name,
                    fac.category,
                    fac.department,
                    ", ".join(fac.courses),
                ),
            )

    def _seed_notifications(self) -> None:
        self.notifications.insert_back(
            NotificationItem(
                "No Classes Entered Yet",
                "Enter sections in Class Data Entry. Rooms stay Available "
                "until you generate/assign the timetable.",
                "Just now",
                True,
            )
        )

    def _load_todays_schedule_from_report(self) -> None:
        self.todays_schedule = SinglyLinkedList()
        if self.timetable_report is None:
            return
        for entry in self.timetable_report.entries:
            if entry.day_index != 0:
                continue
            if entry.slot_index == 0:
                status = "Completed"
            elif entry.slot_index == 1:
                status = "Ongoing"
            else:
                status = "Upcoming"
            self.todays_schedule.append(
                ScheduleItem(
                    teacher=entry.teacher,
                    department=entry.department,
                    subject=entry.subject,
                    section=entry.section_code,
                    classroom=entry.room_code,
                    timing=entry.time_label,
                    status=status,
                )
            )

    def _apply_room_statuses_from_report(self) -> None:
        """Rooms used by the generated timetable become Occupied (assigned).

        Called only after the admin generates/assigns the timetable from
        the entered sections. Before that every room stays Available.
        """
        assigned_by_room: HashTable[str, ScheduledSlot] = HashTable(capacity=67)
        if self.timetable_report is not None:
            for entry in self.timetable_report.entries:
                if assigned_by_room.get(entry.room_code) is None:
                    assigned_by_room.put(entry.room_code, entry)
        for room in self.classrooms:
            assigned = assigned_by_room.get(room.code)
            if assigned is not None:
                room.status = "Occupied"
                room.current_class = f"{assigned.section_code} • {assigned.subject}"
            else:
                room.status = "Available"
                room.current_class = ""

    def regenerate_timetable(
        self,
        avoid_teacher_back_to_back: bool = True,
        prefer_dept_wing: bool = True,
        respect_friday_prayer: bool = True,
        theory_meetings: int = 2,
        seed: int | None = None,
    ) -> TimetableReport:
        """Explicitly run DSA TimetableScheduler using only user-entered class data.

        No pre-stored sections are included — the timetable is built solely
        from sections the user entered via Class Data Entry. With nothing
        entered, the report is empty and every room stays Available.
        """
        self.scheduler = TimetableScheduler(rooms=CLASSROOMS_SPEC, sections=list(self.entered_sections))
        self.search_trie = self.scheduler.search_trie
        self.timetable_report = self.scheduler.generate(
            avoid_teacher_back_to_back=avoid_teacher_back_to_back,
            prefer_dept_wing=prefer_dept_wing,
            respect_friday_prayer=respect_friday_prayer,
            theory_meetings=theory_meetings,
            seed=seed,
        )
        self._load_todays_schedule_from_report()
        self._apply_room_statuses_from_report()
        return self.timetable_report

    def auto_assign_classes(self) -> TimetableReport:
        """Auto-assign teacher + room + day/period for entered sections.

        Same engine as regenerate_timetable: clash-free, capacity-checked,
        labs in lab rooms, and exactly 3 randomly chosen days/week with 1 free lecture.
        Only runs on sections entered by the user; empty start stays empty.
        """
        return self.regenerate_timetable()

    def section_timetable_grid(self, section_code: str):
        """Mon-Fri x 9-period grid (None = Free) for the timetable page."""
        return self.scheduler.section_grid(section_code)

    def free_days_for_section(self, section_code: str) -> int:
        if self.timetable_report is None or not self.timetable_report.free_days_by_section:
            return 0
        return self.timetable_report.free_days_by_section.get(section_code, 0)

    def reset_allocations(self) -> None:
        """Clear schedule & room allocations; all rooms Available again."""
        self.timetable_report = None
        self.todays_schedule = SinglyLinkedList()
        for room in self.classrooms:
            room.status = "Available"
            room.current_class = ""

    @property
    def teachers_sample(self) -> SinglyLinkedList[tuple[str, str, str, str]]:
        """Sorted teacher records via BST in-order traversal."""
        return self.teachers_bst.inorder()

    @property
    def total_classrooms(self) -> int:
        return len(self.classrooms)

    @property
    def available_classrooms_count(self) -> int:
        count = 0
        for room in self.classrooms:
            if room.status == "Available":
                count += 1
        return count

    @property
    def occupied_classrooms_count(self) -> int:
        count = 0
        for room in self.classrooms:
            if room.status == "Occupied":
                count += 1
        return count

    @property
    def unassigned_classrooms_count(self) -> int:
        count = 0
        for room in self.classrooms:
            if room.status == "Unassigned":
                count += 1
        return count

    @property
    def scheduled_classes_count(self) -> int:
        if self.timetable_report is None:
            return 0
        return self.timetable_report.scheduled_count

    def get_classroom(self, code: str) -> ClassroomItem | None:
        """O(1) average lookup using custom HashTable."""
        return self.classrooms_index.get(code)

    def enqueue_room_change(
        self,
        previous_room: str,
        new_room: str,
        teacher: str,
        subject: str,
        reason: str,
    ) -> None:
        """Add a room change request to the strict FIFO Queue."""
        self.room_change_queue.enqueue(
            RoomChangeRequest(
                previous_room=previous_room,
                new_room=new_room,
                teacher=teacher,
                subject=subject,
                reason=reason or "Administrative reassignment",
            )
        )

    def process_next_queued_room_change(self) -> RoomChangeItem | None:
        """Dequeue oldest request (FIFO) and apply it."""
        if self.room_change_queue.is_empty():
            return None
        req = self.room_change_queue.dequeue()
        return self.add_room_change(
            req.previous_room,
            req.new_room,
            req.teacher,
            req.subject,
            req.reason,
        )

    def add_room_change(
        self,
        previous_room: str,
        new_room: str,
        teacher: str,
        subject: str,
        reason: str,
    ) -> RoomChangeItem:
        """Apply room change, insert at DoublyLinkedList head, and push Undo snapshot onto LIFO Stack."""
        prev_obj = self.get_classroom(previous_room)
        new_obj = self.get_classroom(new_room)

        snapshot = RoomChangeUndoSnapshot(
            previous_room=previous_room,
            new_room=new_room,
            prev_room_old_status=prev_obj.status if prev_obj else "Unassigned",
            prev_room_old_class=prev_obj.current_class if prev_obj else "",
            new_room_old_status=new_obj.status if new_obj else "Unassigned",
            new_room_old_class=new_obj.current_class if new_obj else "",
            teacher=teacher,
        )
        self.undo_stack.push(snapshot)

        change_item = RoomChangeItem(
            previous_room=previous_room,
            new_room=new_room,
            teacher=teacher,
            subject=subject,
            time="Just now",
            reason=reason or "Administrative reassignment",
        )
        self.recent_room_changes.insert_front(change_item)

        if prev_obj is not None:
            prev_obj.status = "Available"
            prev_obj.current_class = ""
        if new_obj is not None:
            new_obj.status = "Occupied"
            new_obj.current_class = f"{subject} • {teacher.split()[0]}"

        for sched in self.todays_schedule:
            if sched.classroom == previous_room and sched.teacher == teacher:
                sched.classroom = new_room

        self.notifications.insert_front(
            NotificationItem(
                title=f"Room Changed: {previous_room} → {new_room}",
                detail=f"{teacher} reassigned for {subject}.",
                time_ago="Just now",
                unread=True,
            )
        )
        return change_item

    def undo_last_room_change(self) -> RoomChangeUndoSnapshot | None:
        """Pop the most recent room change from the LIFO Stack and revert state."""
        if self.undo_stack.is_empty():
            return None
        snapshot = self.undo_stack.pop()
        if not self.recent_room_changes.is_empty():
            self.recent_room_changes.remove_front()

        prev_obj = self.get_classroom(snapshot.previous_room)
        new_obj = self.get_classroom(snapshot.new_room)
        if prev_obj is not None:
            prev_obj.status = snapshot.prev_room_old_status
            prev_obj.current_class = snapshot.prev_room_old_class
        if new_obj is not None:
            new_obj.status = snapshot.new_room_old_status
            new_obj.current_class = snapshot.new_room_old_class

        for sched in self.todays_schedule:
            if sched.classroom == snapshot.new_room and sched.teacher == snapshot.teacher:
                sched.classroom = snapshot.previous_room

        self.notifications.insert_front(
            NotificationItem(
                title=f"Undo Room Change: {snapshot.new_room} → {snapshot.previous_room}",
                detail=f"Reverted reassignment for {snapshot.teacher} via LIFO Stack.",
                time_ago="Just now",
                unread=True,
            )
        )
        return snapshot
