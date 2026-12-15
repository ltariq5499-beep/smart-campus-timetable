"""DSA-Powered Clash-Free Timetable Scheduling Engine.

Uses pure custom Data Structures from app.dsa.structures:
- ConflictGraph (HashTable + SinglyLinkedList adjacency lists, Welsh-Powell coloring)
- MinHeap (MRV degree/strength priority ordering + Best-Fit room capacity selection)
- HashTable (O(1) clash detection for section/teacher/room time slots & load balancing)
- SinglyLinkedList (scheduled slot list & per-entity schedule queries)
- Stack (placement history & backtracking repair stack)
- Queue (BFS conflict component traversal & unplaced retry queue)
- BinarySearchTree (sorted section/teacher/room views)
- Trie (O(L) prefix search across all teachers, sections, courses, and rooms)
"""

from __future__ import annotations

from dataclasses import dataclass
import random

from app.data.fall_2026_data import (
    CLASSROOMS_SPEC,
    FACULTY_DATA,
    SECTIONS_DATA,
    RoomSpec,
    SectionSpec,
    get_candidate_teachers,
    normalize_course_key,
)
from app.dsa.structures import (
    BinarySearchTree,
    ConflictGraph,
    HashTable,
    MinHeap,
    Queue,
    SinglyLinkedList,
    Stack,
    Trie,
)

DAYS: tuple[str, ...] = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")
# 9 one-lecture periods, exactly like the printed BSAI-3B timetable grid.
TIME_SLOTS: tuple[str, ...] = (
    "8:30 - 9:20",
    "9:25 - 10:15",
    "10:20 - 11:10",
    "11:15 - 12:05",
    "12:10 - 1:00",
    "1:05 - 1:55",
    "2:00 - 2:50",
    "2:55 - 3:45",
    "3:50 - 4:40",
)
PERIODS_PER_DAY = len(TIME_SLOTS)  # 9
LAB_DURATION_PERIODS = 3  # a lab is one long block of 3 consecutive periods
FREE_DAYS_REQUIRED = 3  # exactly 3 randomly chosen days/week get 1 free lecture
FRIDAY_PRAYER_SLOT = 5  # Friday period 6 (1:05 - 1:55) kept free for Friday prayer


def choose_free_lecture_days(
    rng: random.Random,
) -> dict[int, int]:
    """Randomly choose exactly 3 days and 1 free period on each chosen day.

    Returns {day_index: period_index}. The other 2 days have no reserved
    free period, so classes are packed as fully/compactly as possible there.
    The free period is a mid-day period (3-6, 1-based) so it can sit between
    classes, and it is never the Friday prayer period.
    """
    chosen_days = sorted(rng.sample(range(len(DAYS)), FREE_DAYS_REQUIRED))
    result: dict[int, int] = {}
    for day in chosen_days:
        # Friday: keep the free lecture before the prayer period so the
        # prayer break does not become a second internal gap.
        options = [2, 3] if day == 4 else [2, 3, 4, 5]
        result[day] = rng.choice(options)
    return result


@dataclass(frozen=True)
class CourseSession:
    session_id: str
    section_code: str
    program: str
    department: str
    semester: int
    strength: int
    subject: str
    is_lab: bool
    meeting_no: int
    teacher: str


@dataclass
class ScheduledSlot:
    session_id: str
    section_code: str
    program: str
    department: str
    semester: int
    strength: int
    subject: str
    is_lab: bool
    teacher: str
    room_code: str
    room_building: str
    room_capacity: int
    day_index: int
    slot_index: int  # first period (0-based); labs span duration_periods
    duration_periods: int = 1

    @property
    def day_name(self) -> str:
        return DAYS[self.day_index]

    @property
    def end_slot_index(self) -> int:
        return self.slot_index + self.duration_periods - 1

    @property
    def period_label(self) -> str:
        if self.duration_periods > 1:
            return f"Periods {self.slot_index + 1}-{self.end_slot_index + 1}"
        return f"Period {self.slot_index + 1}"

    @property
    def time_label(self) -> str:
        start = TIME_SLOTS[self.slot_index].split(" - ")[0]
        end = TIME_SLOTS[self.end_slot_index].split(" - ")[1]
        return f"{start} - {end}"

    def occupies(self, day_index: int, slot_index: int) -> bool:
        return (
            self.day_index == day_index
            and self.slot_index <= slot_index <= self.end_slot_index
        )


@dataclass
class TimetableReport:
    total_sessions: int
    scheduled_count: int
    unscheduled: SinglyLinkedList[CourseSession]
    graph_vertices: int
    graph_edges: int
    welsh_powell_colors: int
    section_clashes: int
    teacher_clashes: int
    room_clashes: int
    capacity_violations: int
    entries: SinglyLinkedList[ScheduledSlot]
    conflict_graph: ConflictGraph[str]
    # section_code -> number of days with >=1 internal free lecture
    free_days_by_section: dict[str, int] | None = None
    # section_code -> {day_index: free period_index}; exactly 3 random days
    designated_free_periods: dict[str, dict[int, int]] | None = None
    # sections that could not satisfy the free-lecture rule (reported, not hidden)
    free_rule_violations: tuple[str, ...] = ()

    @property
    def free_rule_satisfied(self) -> bool:
        return len(self.free_rule_violations) == 0

    @property
    def is_valid(self) -> bool:
        return (
            len(self.unscheduled) == 0
            and self.section_clashes == 0
            and self.teacher_clashes == 0
            and self.room_clashes == 0
            and self.capacity_violations == 0
            and self.free_rule_satisfied
        )


def _is_lab_subject(subject: str) -> bool:
    s = subject.strip().lower()
    return (
        "lab" in s
        or "applied phy/dld" in s
        or normalize_course_key(s).endswith("-lab")
    )


class TimetableScheduler:
    """Generates and queries a complete clash-free Fall 2026 timetable."""

    def __init__(
        self,
        rooms: list[RoomSpec] | None = None,
        sections: list[SectionSpec] | None = None,
    ) -> None:
        self.rooms = rooms if rooms is not None else CLASSROOMS_SPEC
        self.sections = sections if sections is not None else SECTIONS_DATA
        self.last_report: TimetableReport | None = None
        self.search_trie: Trie[tuple[str, str]] = Trie()
        self._build_search_trie()

    def _build_search_trie(self) -> None:
        for f in FACULTY_DATA:
            self.search_trie.insert(f.name, ("Faculty", f.name))
            for part in f.name.split():
                if len(part) >= 3:
                    self.search_trie.insert(part, ("Faculty", f.name))
        for r in self.rooms:
            self.search_trie.insert(r.code, ("Room", f"{r.code} ({r.building}, {r.capacity})"))
            self.search_trie.insert(r.building, ("Room", f"{r.code} ({r.building}, {r.capacity})"))
        for s in self.sections:
            self.search_trie.insert(s.code, ("Section", f"{s.code} ({s.department}, {s.strength} students)"))
            for sub in s.subjects:
                self.search_trie.insert(sub, ("Course", f"{sub} — {s.code}"))

    def _build_sessions(self, theory_meetings: int = 2) -> SinglyLinkedList[CourseSession]:
        """Expand all sections' subjects into weekly sessions with load-balanced teachers."""
        teacher_load: HashTable[str, int] = HashTable(capacity=127)
        for f in FACULTY_DATA:
            teacher_load.put(f.name, 0)

        sessions: SinglyLinkedList[CourseSession] = SinglyLinkedList()
        # Sort sections largest-first using MinHeap so constrained large rooms/teachers balance cleanly
        sec_heap: MinHeap[tuple[int, str, int, SectionSpec]] = MinHeap()
        _tie = 0
        for sec in self.sections:
            sec_heap.push((-sec.strength, sec.code, _tie, sec))
            _tie += 1

        while not sec_heap.is_empty():
            _, _, _, sec = sec_heap.pop()
            for idx, sub in enumerate(sec.subjects):
                is_lab = _is_lab_subject(sub)
                meetings = 1 if is_lab else theory_meetings
                candidates = get_candidate_teachers(sub)

                # Choose least-loaded candidate teacher via MinHeap
                cand_heap: MinHeap[tuple[int, str]] = MinHeap()
                for cand in candidates:
                    load = teacher_load.get(cand, 0) or 0
                    cand_heap.push((load, cand))
                chosen_teacher = cand_heap.pop()[1]
                teacher_load.put(chosen_teacher, (teacher_load.get(chosen_teacher, 0) or 0) + meetings)

                for m in range(1, meetings + 1):
                    sid = f"{sec.code}::{idx}::{m}"
                    sessions.append(
                        CourseSession(
                            session_id=sid,
                            section_code=sec.code,
                            program=sec.program,
                            department=sec.department,
                            semester=sec.semester,
                            strength=sec.strength,
                            subject=sub,
                            is_lab=is_lab,
                            meeting_no=m,
                            teacher=chosen_teacher,
                        )
                    )
        return sessions

    def _build_conflict_graph(
        self, sessions: SinglyLinkedList[CourseSession]
    ) -> tuple[ConflictGraph[str], HashTable[str, CourseSession]]:
        """Build ConflictGraph connecting sessions sharing a section or teacher."""
        graph: ConflictGraph[str] = ConflictGraph(capacity=1021)
        session_map: HashTable[str, CourseSession] = HashTable(capacity=1021)

        by_section: HashTable[str, SinglyLinkedList[str]] = HashTable(capacity=67)
        by_teacher: HashTable[str, SinglyLinkedList[str]] = HashTable(capacity=127)

        for sess in sessions:
            session_map.put(sess.session_id, sess)
            graph.add_vertex(sess.session_id)

            sec_list = by_section.get(sess.section_code)
            if sec_list is None:
                sec_list = SinglyLinkedList()
                by_section.put(sess.section_code, sec_list)
            for other_id in sec_list:
                graph.add_edge(sess.session_id, other_id)
            sec_list.append(sess.session_id)

            t_list = by_teacher.get(sess.teacher)
            if t_list is None:
                t_list = SinglyLinkedList()
                by_teacher.put(sess.teacher, t_list)
            for other_id in t_list:
                graph.add_edge(sess.session_id, other_id)
            t_list.append(sess.session_id)

        return graph, session_map

    def generate(
        self,
        avoid_teacher_back_to_back: bool = True,
        prefer_dept_wing: bool = True,
        respect_friday_prayer: bool = True,
        theory_meetings: int = 2,
        free_days_required: int = FREE_DAYS_REQUIRED,
        seed: int | None = None,
    ) -> TimetableReport:
        """Auto-assign teacher + room + day/period for every entered section.

        Clash-free for section, teacher and room; room capacity >= strength;
        labs are 3-period blocks in lab-type rooms when available. On each
        generation, exactly ``free_days_required`` days are chosen at random
        per section and exactly one free lecture period is reserved on each
        chosen day; the remaining days have no reserved free period and are
        packed as compactly as possible. Pass ``seed`` for deterministic
        random choices (used in tests); the app leaves it random.
        Sessions that cannot fit are reported in ``unscheduled`` (and free-rule
        failures in ``free_rule_violations``) instead of silently violating.
        """
        sessions = self._build_sessions(theory_meetings=theory_meetings)
        graph, session_map = self._build_conflict_graph(sessions)
        colors = graph.welsh_powell_coloring()
        max_color = max((c + 1 for c in colors.values()), default=0)

        rng = random.Random(seed)
        designated_free: dict[str, dict[int, int]] = {
            sec.code: choose_free_lecture_days(rng) for sec in self.sections
        }

        def reserved_break_period(section_code: str, day_index: int) -> int | None:
            return designated_free.get(section_code, {}).get(day_index)

        section_busy: HashTable[tuple[str, int, int], bool] = HashTable(capacity=2048)
        teacher_busy: HashTable[tuple[str, int, int], bool] = HashTable(capacity=4096)
        room_busy: HashTable[tuple[str, int, int], bool] = HashTable(capacity=4096)
        section_day_load: HashTable[tuple[str, int], int] = HashTable(capacity=257)
        subject_day_used: HashTable[tuple[str, str, int], bool] = HashTable(capacity=2048)

        pq: MinHeap[tuple[int, int, int, int, str]] = MinHeap()
        for sess in sessions:
            deg = graph.degree(sess.session_id)
            tier = 2 if sess.strength > 50 else (1 if sess.strength > 45 else 0)
            # Labs first (long blocks are hardest to fit), then large sections.
            pq.push((0 if sess.is_lab else 1, -tier, -sess.strength, -deg, sess.session_id))

        placement_stack: Stack[ScheduledSlot] = Stack()
        retry_queue: Queue[CourseSession] = Queue()
        room_usage: dict[str, int] = {}  # spread classes across equal rooms

        def duration(sess: CourseSession) -> int:
            return LAB_DURATION_PERIODS if sess.is_lab else 1

        def periods_free(sess: CourseSession, teacher: str, day: int, start: int) -> bool:
            for slot in range(start, start + duration(sess)):
                if slot >= PERIODS_PER_DAY:
                    return False
                if respect_friday_prayer and day == 4 and slot == FRIDAY_PRAYER_SLOT:
                    return False
                if reserved_break_period(sess.section_code, day) == slot:
                    return False  # reserved free lecture: never assign here
                if section_busy.contains((sess.section_code, day, slot)):
                    return False
                if teacher_busy.contains((teacher, day, slot)):
                    return False
            return True

        def mark(entry: ScheduledSlot, busy: bool) -> None:
            for slot in range(entry.slot_index, entry.end_slot_index + 1):
                for table, key in (
                    (section_busy, (entry.section_code, entry.day_index, slot)),
                    (teacher_busy, (entry.teacher, entry.day_index, slot)),
                    (room_busy, (entry.room_code, entry.day_index, slot)),
                ):
                    if busy:
                        table.put(key, True)
                    else:
                        table.remove(key)
            room_usage[entry.room_code] = room_usage.get(entry.room_code, 0) + (
                entry.duration_periods if busy else -entry.duration_periods
            )
            delta = entry.duration_periods if busy else -entry.duration_periods
            section_day_load.put(
                (entry.section_code, entry.day_index),
                (section_day_load.get((entry.section_code, entry.day_index), 0) or 0) + delta,
            )
            if busy:
                subject_day_used.put((entry.section_code, entry.subject, entry.day_index), True)

        def try_place(
            sess: CourseSession,
            allow_same_day: bool,
            allow_back_to_back: bool,
            override_teacher: str | None = None,
        ) -> ScheduledSlot | None:
            teacher_name = override_teacher or sess.teacher
            dur = duration(sess)
            slot_heap: MinHeap[tuple[int, int, int]] = MinHeap()
            for day_idx in range(len(DAYS)):
                if not allow_same_day and subject_day_used.contains(
                    (sess.section_code, sess.subject, day_idx)
                ):
                    continue
                for start in range(0, PERIODS_PER_DAY - dur + 1):
                    if not periods_free(sess, teacher_name, day_idx, start):
                        continue
                    # Teacher back-to-back (outside this block)
                    t_b2b = teacher_busy.contains((teacher_name, day_idx, start - 1)) or (
                        teacher_busy.contains((teacher_name, day_idx, start + dur))
                    )
                    if avoid_teacher_back_to_back and t_b2b and not allow_back_to_back:
                        continue
                    # Compact packing: classes sit next to each other with no
                    # extra gaps. The ONLY planned gap is the single free
                    # lecture on each of the 3 randomly chosen days; the
                    # other 2 days are packed as full/compact as possible.
                    brk = reserved_break_period(sess.section_code, day_idx)
                    sec_adjacent = section_busy.contains(
                        (sess.section_code, day_idx, start - 1)
                    ) or section_busy.contains((sess.section_code, day_idx, start + dur))
                    next_to_break = brk is not None and (
                        start + dur == brk or start == brk + 1
                    )
                    sec_load = section_day_load.get((sess.section_code, day_idx), 0) or 0
                    score = sec_load * 18 + start * 2
                    if sec_load > 0 and not sec_adjacent and not next_to_break:
                        # Would create an unplanned free gap inside the day.
                        score += 70 if brk is None else 45
                    if sec_adjacent:
                        score -= 20
                    if next_to_break:
                        score -= 15
                    if t_b2b:
                        score += 50
                    if brk is not None:
                        # Reward classes on BOTH sides of the free lecture so
                        # it is a real break between classes.
                        has_before = any(
                            section_busy.contains((sess.section_code, day_idx, s))
                            for s in range(brk)
                        )
                        has_after = any(
                            section_busy.contains((sess.section_code, day_idx, s))
                            for s in range(brk + 1, PERIODS_PER_DAY)
                        )
                        if start + dur - 1 < brk and not has_before:
                            score -= 90
                        if start > brk and not has_after:
                            score -= 90
                    slot_heap.push((score, day_idx, start))

            while not slot_heap.is_empty():
                _, day_idx, start = slot_heap.pop()
                room = self._pick_best_fit_room(
                    sess, day_idx, start, room_busy, prefer_dept_wing, room_usage
                )
                if room is not None:
                    entry = ScheduledSlot(
                        session_id=sess.session_id,
                        section_code=sess.section_code,
                        program=sess.program,
                        department=sess.department,
                        semester=sess.semester,
                        strength=sess.strength,
                        subject=sess.subject,
                        is_lab=sess.is_lab,
                        teacher=teacher_name,
                        room_code=room.code,
                        room_building=room.building,
                        room_capacity=room.capacity,
                        day_index=day_idx,
                        slot_index=start,
                        duration_periods=dur,
                    )
                    mark(entry, True)
                    placement_stack.push(entry)
                    return entry
            return None

        def try_swap_repair(sess: CourseSession) -> ScheduledSlot | None:
            """1-step Stack backtracking: move one blocking placement elsewhere."""
            temp_stack: Stack[ScheduledSlot] = Stack()
            repaired: ScheduledSlot | None = None
            while not placement_stack.is_empty():
                candidate = placement_stack.pop()
                mark(candidate, False)
                moved_entry = None
                # Can candidate move to a different day/start (same teacher)?
                cand_sess = CourseSession(
                    candidate.session_id, candidate.section_code, candidate.program,
                    candidate.department, candidate.semester, candidate.strength,
                    candidate.subject, candidate.is_lab, 1, candidate.teacher,
                )
                for d_new in range(len(DAYS)):
                    for s_new in range(0, PERIODS_PER_DAY - candidate.duration_periods + 1):
                        if (d_new, s_new) == (candidate.day_index, candidate.slot_index):
                            continue
                        if not periods_free(cand_sess, candidate.teacher, d_new, s_new):
                            continue
                        room = self._pick_best_fit_room(
                            cand_sess, d_new, s_new, room_busy, prefer_dept_wing, room_usage
                        )
                        if room is None:
                            continue
                        moved_entry = ScheduledSlot(
                            session_id=candidate.session_id,
                            section_code=candidate.section_code,
                            program=candidate.program,
                            department=candidate.department,
                            semester=candidate.semester,
                            strength=candidate.strength,
                            subject=candidate.subject,
                            is_lab=candidate.is_lab,
                            teacher=candidate.teacher,
                            room_code=room.code,
                            room_building=room.building,
                            room_capacity=room.capacity,
                            day_index=d_new,
                            slot_index=s_new,
                            duration_periods=candidate.duration_periods,
                        )
                        break
                    if moved_entry is not None:
                        break
                if moved_entry is None:
                    mark(candidate, True)
                    temp_stack.push(candidate)
                    continue
                mark(moved_entry, True)
                temp_stack.push(moved_entry)
                repaired = try_place(sess, allow_same_day=True, allow_back_to_back=True)
                if repaired is not None:
                    break
                # Repair failed: keep the moved placement (still valid) and stop.
                break
            while not temp_stack.is_empty():
                placement_stack.push(temp_stack.pop())
            return repaired

        while not pq.is_empty():
            *_, sid = pq.pop()
            sess = session_map.get(sid)
            if sess is None:
                continue
            placed = try_place(sess, allow_same_day=False, allow_back_to_back=False)
            if placed is None:
                placed = try_place(sess, allow_same_day=False, allow_back_to_back=True)
            if placed is None:
                retry_queue.enqueue(sess)

        unscheduled: SinglyLinkedList[CourseSession] = SinglyLinkedList()
        while not retry_queue.is_empty():
            sess = retry_queue.dequeue()
            placed = try_place(sess, allow_same_day=True, allow_back_to_back=True)
            if placed is None:
                for alt_teacher in get_candidate_teachers(sess.subject):
                    if alt_teacher != sess.teacher:
                        placed = try_place(
                            sess, allow_same_day=True, allow_back_to_back=True,
                            override_teacher=alt_teacher,
                        )
                        if placed is not None:
                            break
            if placed is None:
                placed = try_swap_repair(sess)
            if placed is None:
                unscheduled.append(sess)

        # --- Free-lecture repair -------------------------------------------
        # Sections with a very light load (e.g. one subject in final semester)
        # cannot physically have an internal gap on 3 days; they are exempt
        # and simply reported in free_days_by_section. Every other section
        # must reach free_days_required: relocate its own sessions (Stack
        # backtracking style) until the rule holds or no move improves it.
        period_load: dict[str, int] = {}
        for sess in sessions:
            period_load[sess.section_code] = period_load.get(sess.section_code, 0) + duration(sess)

        def applicable(code: str) -> bool:
            return period_load.get(code, 0) >= 6

        placed_list: list[ScheduledSlot] = []
        while not placement_stack.is_empty():
            placed_list.append(placement_stack.pop())

        def section_free_count(code: str) -> int:
            tmp: SinglyLinkedList[ScheduledSlot] = SinglyLinkedList()
            for e in placed_list:
                if e.section_code == code:
                    tmp.append(e)
            return self.compute_free_days(tmp, [code])[code]

        for _round in range(12):
            violating = [
                sec.code for sec in self.sections
                if applicable(sec.code)
                and section_free_count(sec.code) < free_days_required
            ]
            if not violating:
                break
            improved = False
            for code in violating:
                before = section_free_count(code)
                for idx, entry in enumerate(list(placed_list)):
                    if entry.section_code != code or entry.is_lab:
                        continue
                    mark(entry, False)
                    cand_sess = CourseSession(
                        entry.session_id, entry.section_code, entry.program,
                        entry.department, entry.semester, entry.strength,
                        entry.subject, entry.is_lab, 1, entry.teacher,
                    )
                    best = None
                    for d_new in range(len(DAYS)):
                        for s_new in range(PERIODS_PER_DAY):
                            if (d_new, s_new) == (entry.day_index, entry.slot_index):
                                continue
                            if not periods_free(cand_sess, entry.teacher, d_new, s_new):
                                continue
                            room = self._pick_best_fit_room(
                                cand_sess, d_new, s_new, room_busy, prefer_dept_wing, room_usage
                            )
                            if room is None:
                                continue
                            trial = ScheduledSlot(
                                session_id=entry.session_id, section_code=entry.section_code,
                                program=entry.program, department=entry.department,
                                semester=entry.semester, strength=entry.strength,
                                subject=entry.subject, is_lab=entry.is_lab,
                                teacher=entry.teacher, room_code=room.code,
                                room_building=room.building, room_capacity=room.capacity,
                                day_index=d_new, slot_index=s_new,
                                duration_periods=entry.duration_periods,
                            )
                            placed_list[idx] = trial
                            if section_free_count(code) > before:
                                best = trial
                                break
                            placed_list[idx] = entry
                        if best is not None:
                            break
                    if best is not None:
                        mark(best, True)
                        improved = True
                        break
                    placed_list[idx] = entry
                    mark(entry, True)
                if improved:
                    break
            if not improved:
                break

        for entry in placed_list:
            placement_stack.push(entry)

        entries_bst: BinarySearchTree[tuple[int, int, str, str], ScheduledSlot] = BinarySearchTree()
        while not placement_stack.is_empty():
            slot = placement_stack.pop()
            entries_bst.insert(
                (slot.day_index, slot.slot_index, slot.section_code, slot.session_id), slot
            )
        entries = entries_bst.inorder()

        sec_clashes, t_clashes, r_clashes, cap_viol = self.verify_entries(entries)
        free_days = self.compute_free_days(entries, [s.code for s in self.sections])
        violations = tuple(
            code
            for code, count in free_days.items()
            if count < free_days_required and period_load.get(code, 0) >= 6
        )
        report = TimetableReport(
            total_sessions=len(sessions),
            scheduled_count=len(entries),
            unscheduled=unscheduled,
            graph_vertices=len(graph),
            graph_edges=graph.edge_count(),
            welsh_powell_colors=max_color,
            section_clashes=sec_clashes,
            teacher_clashes=t_clashes,
            room_clashes=r_clashes,
            capacity_violations=cap_viol,
            entries=entries,
            conflict_graph=graph,
            free_days_by_section=free_days,
            designated_free_periods=designated_free,
            free_rule_violations=violations,
        )
        self.last_report = report
        return report

    @staticmethod
    def compute_free_days(
        entries: SinglyLinkedList[ScheduledSlot], section_codes: list[str]
    ) -> dict[str, int]:
        """Days per section with >=1 free period BETWEEN first and last class."""
        occupied: dict[str, list[set[int]]] = {
            code: [set() for _ in DAYS] for code in section_codes
        }
        for e in entries:
            if e.section_code not in occupied:
                occupied[e.section_code] = [set() for _ in DAYS]
            for slot in range(e.slot_index, e.end_slot_index + 1):
                occupied[e.section_code][e.day_index].add(slot)
        result: dict[str, int] = {}
        for code, days in occupied.items():
            count = 0
            for slots in days:
                if len(slots) >= 2:
                    span = max(slots) - min(slots) + 1
                    if span > len(slots):  # a gap inside the day = free lecture
                        count += 1
            result[code] = count
        return result

    def section_grid(
        self, section_code: str
    ) -> list[list[ScheduledSlot | None]]:
        """Mon-Fri x 9-period grid for one section (None = Free). Labs fill
        every period of their block, like the printed timetable."""
        grid: list[list[ScheduledSlot | None]] = [
            [None] * PERIODS_PER_DAY for _ in DAYS
        ]
        if self.last_report is None:
            return grid
        for e in self.last_report.entries:
            if e.section_code != section_code:
                continue
            for slot in range(e.slot_index, e.end_slot_index + 1):
                grid[e.day_index][slot] = e
        return grid

    def _pick_best_fit_room(
        self,
        sess: CourseSession,
        day_idx: int,
        slot_idx: int,
        room_busy: HashTable[tuple[str, int, int], bool],
        prefer_dept_wing: bool,
        room_usage: dict[str, int] | None = None,
    ) -> RoomSpec | None:
        """Select optimal available room via MinHeap (Best-Fit capacity + wing preference)."""
        room_heap: MinHeap[tuple[int, int, int, int, str, RoomSpec]] = MinHeap()
        for room in self.rooms:
            if room.capacity < sess.strength:
                continue
            dur = LAB_DURATION_PERIODS if sess.is_lab else 1
            if any(
                room_busy.contains((room.code, day_idx, slot))
                for slot in range(slot_idx, slot_idx + dur)
            ):
                continue

            waste = room.capacity - sess.strength
            wing_penalty = 0
            if prefer_dept_wing:
                if sess.is_lab and room.building == "CS Dept":
                    wing_penalty = 0
                elif sess.department in ("Computer Science", "Artificial Intelligence", "Software Engineering", "Information Technology"):
                    wing_penalty = 0 if room.building in ("CS Dept", "Old DLD") else 2
            # Labs prefer lab-type rooms; theory prefers normal lecture rooms.
            is_lab_room = "lab" in room.room_type.lower()
            if sess.is_lab:
                type_penalty = 0 if is_lab_room else 3
            else:
                type_penalty = 1 if is_lab_room else 0
            usage = (room_usage or {}).get(room.code, 0)
            room_heap.push((type_penalty, waste, usage, wing_penalty, room.code, room))

        if room_heap.is_empty():
            return None
        return room_heap.pop()[5]

    @staticmethod
    def verify_entries(entries: SinglyLinkedList[ScheduledSlot]) -> tuple[int, int, int, int]:
        """Verify zero section, teacher, room clashes and zero capacity violations using HashTable."""
        sec_seen: HashTable[tuple[str, int, int], bool] = HashTable(capacity=1021)
        teacher_seen: HashTable[tuple[str, int, int], bool] = HashTable(capacity=2053)
        room_seen: HashTable[tuple[str, int, int], bool] = HashTable(capacity=2053)

        sec_clashes = 0
        teacher_clashes = 0
        room_clashes = 0
        cap_violations = 0

        for e in entries:
            for slot in range(e.slot_index, e.end_slot_index + 1):
                sk = (e.section_code, e.day_index, slot)
                if sec_seen.contains(sk):
                    sec_clashes += 1
                sec_seen.put(sk, True)

                tk = (e.teacher, e.day_index, slot)
                if teacher_seen.contains(tk):
                    teacher_clashes += 1
                teacher_seen.put(tk, True)

                rk = (e.room_code, e.day_index, slot)
                if room_seen.contains(rk):
                    room_clashes += 1
                room_seen.put(rk, True)

            if e.strength > e.room_capacity:
                cap_violations += 1

        return sec_clashes, teacher_clashes, room_clashes, cap_violations

    def get_section_timetable(self, section_code: str) -> SinglyLinkedList[ScheduledSlot]:
        if self.last_report is None:
            return SinglyLinkedList()  # empty start: nothing auto-assigned yet
        return self.last_report.entries.filter(lambda e: e.section_code == section_code)

    def get_teacher_timetable(self, teacher_name: str) -> SinglyLinkedList[ScheduledSlot]:
        if self.last_report is None:
            return SinglyLinkedList()  # empty start: nothing auto-assigned yet
        return self.last_report.entries.filter(lambda e: e.teacher == teacher_name)

    def get_room_timetable(self, room_code: str) -> SinglyLinkedList[ScheduledSlot]:
        if self.last_report is None:
            return SinglyLinkedList()  # empty start: nothing auto-assigned yet
        return self.last_report.entries.filter(lambda e: e.room_code == room_code)
