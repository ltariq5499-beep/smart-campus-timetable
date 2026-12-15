"""Auto-assign classes, Mon-Fri x 9-period grid, and free-lecture rule."""

import pathlib
import tempfile
import unittest

from app.data.dummy_data import CampusDataStore
from app.data.fall_2026_data import SECTIONS_DATA, SectionSpec
from app.dsa.scheduler import (
    DAYS,
    FREE_DAYS_REQUIRED,
    LAB_DURATION_PERIODS,
    PERIODS_PER_DAY,
    TIME_SLOTS,
    TimetableScheduler,
)
from app.timetable_export import export_timetable_csv, export_timetable_pdf


def bsai_3b() -> SectionSpec:
    return next(s for s in SECTIONS_DATA if s.code == "BSAI-3B")


class TestAutoAssign(unittest.TestCase):
    def test_grid_shape_is_mon_fri_by_9_periods(self) -> None:
        self.assertEqual(DAYS, ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday"))
        self.assertEqual(PERIODS_PER_DAY, 9)
        self.assertEqual(TIME_SLOTS[0], "8:30 - 9:20")
        self.assertEqual(TIME_SLOTS[8], "3:50 - 4:40")

        scheduler = TimetableScheduler(sections=[bsai_3b()])
        scheduler.generate(seed=7)
        grid = scheduler.section_grid("BSAI-3B")
        self.assertEqual(len(grid), 5)
        self.assertTrue(all(len(row) == 9 for row in grid))
        # Every occupied cell carries room + subject + teacher (printed style)
        for row in grid:
            for cell in row:
                if cell is not None:
                    self.assertTrue(cell.room_code)
                    self.assertTrue(cell.subject)
                    self.assertTrue(cell.teacher)

    def test_auto_assign_clash_free_and_capacity_respected(self) -> None:
        scheduler = TimetableScheduler(sections=[bsai_3b()])
        report = scheduler.generate(seed=7)
        self.assertTrue(report.is_valid)
        self.assertEqual(len(report.unscheduled), 0)
        self.assertEqual(report.section_clashes, 0)
        self.assertEqual(report.teacher_clashes, 0)
        self.assertEqual(report.room_clashes, 0)
        self.assertEqual(report.capacity_violations, 0)
        for entry in report.entries:
            self.assertGreaterEqual(entry.room_capacity, entry.strength)
            self.assertTrue(entry.teacher)
            self.assertTrue(entry.room_code)
            if entry.is_lab:
                self.assertEqual(entry.duration_periods, LAB_DURATION_PERIODS)
                # Lab occupies 3 consecutive cells in the grid
                grid = scheduler.section_grid("BSAI-3B")
                cells = [
                    grid[entry.day_index][p]
                    for p in range(entry.slot_index, entry.end_slot_index + 1)
                ]
                self.assertTrue(all(c is entry for c in cells))

    def test_exactly_3_random_days_with_one_free_lecture_bsai_3b(self) -> None:
        scheduler = TimetableScheduler(sections=[bsai_3b()])
        report = scheduler.generate(seed=7)
        self.assertEqual(
            report.free_days_by_section["BSAI-3B"], FREE_DAYS_REQUIRED
        )
        self.assertTrue(report.free_rule_satisfied)
        # Exactly 3 randomly chosen days, exactly 1 designated free period
        # on each, and that period is never assigned.
        chosen = report.designated_free_periods["BSAI-3B"]
        self.assertEqual(len(chosen), 3)
        grid = scheduler.section_grid("BSAI-3B")
        for day, period in chosen.items():
            self.assertIsNone(grid[day][period])
            # A real break: classes on both sides of the free lecture.
            self.assertTrue(any(grid[day][p] is not None for p in range(period)))
            self.assertTrue(
                any(grid[day][p] is not None for p in range(period + 1, 9))
            )
        # The other 2 days have no internal free gap (packed full/compact),
        # and chosen days have no extra internal gap beyond the free lecture
        # (Friday prayer period excluded).
        for day, row in enumerate(grid):
            occupied = [i for i, cell in enumerate(row) if cell is not None]
            internal_gaps = [
                i for i in range(min(occupied), max(occupied) + 1)
                if row[i] is None and not (day == 4 and i == 5)
            ]
            if day in chosen:
                self.assertEqual(internal_gaps, [chosen[day]])
            else:
                self.assertEqual(internal_gaps, [])

    def test_full_dataset_auto_assign_and_free_rule(self) -> None:
        report = TimetableScheduler().generate(seed=7)
        self.assertTrue(report.is_valid)
        self.assertEqual(report.scheduled_count, report.total_sessions)
        self.assertEqual(len(report.unscheduled), 0)
        self.assertEqual(report.free_rule_violations, ())
        # Every section with a normal load gets >= 3 free-lecture days
        for sec in SECTIONS_DATA:
            if sec.code == "BSAI-8th":
                continue  # single-subject final semester: physically exempt
            self.assertGreaterEqual(
                report.free_days_by_section[sec.code],
                FREE_DAYS_REQUIRED,
                sec.code,
            )

    def test_empty_start_then_auto_assign_after_entry(self) -> None:
        store = CampusDataStore()
        # Empty start (v2 behaviour): nothing assigned, all rooms Available
        self.assertIsNone(store.timetable_report)
        self.assertEqual(store.scheduled_classes_count, 0)
        self.assertEqual(store.occupied_classrooms_count, 0)
        self.assertEqual(store.available_classrooms_count, 32)
        grid = store.section_timetable_grid("BSAI-3B")
        self.assertTrue(all(cell is None for row in grid for cell in row))

        # She enters a section, then auto-assign runs
        store.add_entered_section(bsai_3b())
        report = store.regenerate_timetable(seed=7)
        self.assertTrue(report.is_valid)
        self.assertGreater(report.scheduled_count, 0)
        self.assertGreater(store.occupied_classrooms_count, 0)
        self.assertGreaterEqual(store.free_days_for_section("BSAI-3B"), 3)
        grid = store.section_timetable_grid("BSAI-3B")
        self.assertTrue(any(cell is not None for row in grid for cell in row))
        self.assertTrue(any(cell is None for row in grid for cell in row))  # Free cells

    def test_free_days_are_random_not_fixed(self) -> None:
        chosen_sets = set()
        for seed in range(12):
            report = TimetableScheduler(sections=[bsai_3b()]).generate(seed=seed)
            chosen = report.designated_free_periods["BSAI-3B"]
            self.assertEqual(len(chosen), 3)
            chosen_sets.add(tuple(sorted(chosen)))
        # Not always the same fixed days (for example Mon/Wed/Fri).
        self.assertGreater(len(chosen_sets), 3)

    def test_download_csv_and_pdf_files_are_created(self) -> None:
        scheduler = TimetableScheduler(sections=[bsai_3b()])
        scheduler.generate(seed=7)
        grid = scheduler.section_grid("BSAI-3B")
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = export_timetable_csv(grid, "BSAI-3B", pathlib.Path(tmp) / "BSAI-3B_timetable.csv")
            pdf_path = export_timetable_pdf(grid, "BSAI-3B", pathlib.Path(tmp) / "BSAI-3B_timetable.pdf")
            self.assertGreater(csv_path.stat().st_size, 200)
            self.assertGreater(pdf_path.stat().st_size, 1000)
            csv_text = csv_path.read_text(encoding="utf-8")
            self.assertIn("BSAI-3B", csv_text)
            self.assertIn("Monday", csv_text)
            self.assertIn("Free", csv_text)
            self.assertTrue(pdf_path.read_bytes().startswith(b"%PDF"))

    def test_no_urdu_text_in_code_or_readme(self) -> None:
        root = pathlib.Path(__file__).resolve().parent.parent
        roman_urdu = {
            "pehle", "mein", "karo", "nahi", "wala", "wali", "khaali",
            "dabao", "jayengi", "konsi", "huay", "sakay", "kiye", "jati",
        }
        for path in root.rglob("*"):
            if path.suffix not in (".py", ".md", ".txt"):
                continue
            if "__pycache__" in path.parts or "tests" in path.parts:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            self.assertFalse(
                any("\u0600" <= ch <= "\u06ff" for ch in text),
                f"Urdu script found in {path}",
            )
            words = {w.strip(".,:;()[]{}'\"").lower() for w in text.split()}
            self.assertFalse(
                words & roman_urdu,
                f"Roman Urdu words {words & roman_urdu} found in {path}",
            )

    def test_impossible_load_reports_unscheduled_not_silent(self) -> None:
        # A section stronger than every room can never be assigned;
        # it must appear in unscheduled instead of being silently dropped.
        huge = SectionSpec(
            "TEST-1", "BSAI", "Artificial Intelligence", 3, 500, "Morning",
            ("Data Structures-T",),
        )
        report = TimetableScheduler(sections=[huge]).generate(seed=7)
        self.assertFalse(report.is_valid)
        self.assertEqual(len(report.unscheduled), 2)  # 2 theory meetings
        self.assertEqual(report.scheduled_count, 0)


if __name__ == "__main__":
    unittest.main()
