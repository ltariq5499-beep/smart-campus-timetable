"""Catalog data, empty-start store, and clash-free timetable generation."""

import unittest

from app.data.dummy_data import CampusDataStore
from app.data.fall_2026_data import CLASSROOMS_SPEC, FACULTY_DATA, SECTIONS_DATA
from app.dsa.scheduler import TimetableScheduler


class TestFall2026DatasetAndScheduler(unittest.TestCase):
    def test_exact_room_counts_and_capacities(self) -> None:
        self.assertEqual(len(CLASSROOMS_SPEC), 32)

        old_dld = [r for r in CLASSROOMS_SPEC if r.building == "Old DLD"]
        eng = [r for r in CLASSROOMS_SPEC if r.building == "English Dept"]
        ms = [r for r in CLASSROOMS_SPEC if r.building == "MS Dept"]
        cs_1_4 = [r for r in CLASSROOMS_SPEC if r.building == "CS Dept" and r.code in {f"CS-{i}" for i in range(1, 5)}]
        cs_5_16 = [r for r in CLASSROOMS_SPEC if r.building == "CS Dept" and r.code in {f"CS-{i}" for i in range(5, 17)}]

        self.assertEqual(len(old_dld), 1)
        self.assertEqual(old_dld[0].capacity, 50)

        self.assertEqual(len(eng), 8)
        self.assertTrue(all(r.capacity == 45 for r in eng))

        self.assertEqual(len(ms), 7)
        self.assertTrue(all(r.capacity == 40 for r in ms))

        self.assertEqual(len(cs_1_4), 4)
        self.assertTrue(all(r.capacity == 70 for r in cs_1_4))

        self.assertEqual(len(cs_5_16), 12)
        self.assertTrue(all(r.capacity == 40 for r in cs_5_16))

    def test_exact_faculty_and_program_semesters(self) -> None:
        self.assertEqual(len(FACULTY_DATA), 64)
        self.assertEqual(len(SECTIONS_DATA), 38)

        cs_sems = {s.semester for s in SECTIONS_DATA if s.program == "BSCS"}
        ai_sems = {s.semester for s in SECTIONS_DATA if s.program == "BSAI"}
        it_sems = {s.semester for s in SECTIONS_DATA if s.program == "BSIT"}
        se_sems = {s.semester for s in SECTIONS_DATA if s.program == "BSSE"}

        self.assertEqual(cs_sems, set(range(1, 9)))
        self.assertEqual(ai_sems, set(range(1, 9)))
        self.assertEqual(it_sems, set(range(1, 9)))
        self.assertEqual(se_sems, set(range(1, 9)))

    def test_clash_free_timetable_generation(self) -> None:
        scheduler = TimetableScheduler()
        report = scheduler.generate(seed=7)

        self.assertTrue(report.is_valid)
        self.assertEqual(len(report.unscheduled), 0)
        self.assertEqual(report.scheduled_count, report.total_sessions)
        self.assertEqual(report.section_clashes, 0)
        self.assertEqual(report.teacher_clashes, 0)
        self.assertEqual(report.room_clashes, 0)
        self.assertEqual(report.capacity_violations, 0)
        self.assertGreater(report.graph_edges, 0)

    def test_campus_store_integration(self) -> None:
        # Empty start: catalog rooms/faculty exist, but no sections are
        # preloaded, no timetable exists, and every room is Available.
        store = CampusDataStore()
        self.assertEqual(store.total_teachers, 64)
        self.assertEqual(store.total_classrooms, 32)
        self.assertEqual(store.total_sections, 0)
        self.assertEqual(store.total_entered_sections, 0)
        self.assertIsNone(store.timetable_report)
        self.assertEqual(store.scheduled_classes_count, 0)
        self.assertEqual(len(store.teachers_sample), 64)
        self.assertEqual(len(store.sections_sample), 0)
        self.assertEqual(store.available_classrooms_count, 32)
        self.assertEqual(store.occupied_classrooms_count, 0)
        self.assertEqual(store.get_classroom("Old-DLD").capacity, 50)
        self.assertEqual(store.get_classroom("CS-1").capacity, 70)
        self.assertEqual(store.get_classroom("CS-16").capacity, 40)
        self.assertEqual(store.get_classroom("ENG-8").capacity, 45)
        self.assertEqual(store.get_classroom("MS-7").capacity, 40)


if __name__ == "__main__":
    unittest.main()
