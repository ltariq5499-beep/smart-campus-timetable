"""Unit tests verifying strict DSA rules and CampusDataStore integration."""

import unittest

from app.data.dummy_data import CampusDataStore
from app.data.fall_2026_data import SectionSpec
from app.dsa import (
    BinarySearchTree,
    ConflictGraph,
    DoublyLinkedList,
    HashTable,
    MinHeap,
    Queue,
    SinglyLinkedList,
    Stack,
    Trie,
)


class TestDSAStructures(unittest.TestCase):
    def test_singly_linked_list_rules(self) -> None:
        ll: SinglyLinkedList[int] = SinglyLinkedList()
        self.assertTrue(ll.is_empty())
        ll.append(10)
        ll.append(20)
        ll.prepend(5)
        self.assertEqual(list(ll), [5, 10, 20])
        self.assertEqual(ll.head.data, 5)
        self.assertEqual(ll.tail.data, 20)

        removed = ll.delete_first(lambda x: x == 20)
        self.assertEqual(removed, 20)
        self.assertEqual(ll.tail.data, 10)
        self.assertEqual(len(ll), 2)

    def test_doubly_linked_list_bidirectional_pointers(self) -> None:
        dll: DoublyLinkedList[str] = DoublyLinkedList()
        dll.insert_back("A")
        dll.insert_back("B")
        dll.insert_front("START")
        self.assertEqual(list(dll.iter_forward()), ["START", "A", "B"])
        self.assertEqual(list(dll.iter_backward()), ["B", "A", "START"])
        self.assertEqual(dll.remove_front(), "START")
        self.assertIsNone(dll.head.prev)

    def test_queue_strict_fifo_and_underflow(self) -> None:
        q: Queue[str] = Queue()
        with self.assertRaises(IndexError):
            q.dequeue()
        q.enqueue("First")
        q.enqueue("Second")
        q.enqueue("Third")
        self.assertEqual(q.peek(), "First")
        self.assertEqual(q.dequeue(), "First")
        self.assertEqual(q.dequeue(), "Second")
        self.assertEqual(q.dequeue(), "Third")
        self.assertTrue(q.is_empty())
        self.assertIsNone(q.front)
        self.assertIsNone(q.rear)

    def test_stack_strict_lifo_and_underflow(self) -> None:
        st: Stack[int] = Stack()
        with self.assertRaises(IndexError):
            st.pop()
        st.push(1)
        st.push(2)
        st.push(3)
        self.assertEqual(st.peek(), 3)
        self.assertEqual(st.pop(), 3)
        self.assertEqual(st.pop(), 2)
        self.assertEqual(st.pop(), 1)
        self.assertTrue(st.is_empty())

    def test_hash_table_chaining(self) -> None:
        ht: HashTable[str, int] = HashTable(capacity=7)
        for i in range(25):  # force collisions
            ht.put(f"R-{i}", i * 10)
        self.assertEqual(len(ht), 25)
        self.assertEqual(ht.get("R-14"), 140)
        self.assertTrue(ht.contains("R-14"))
        ht.put("R-14", 999)
        self.assertEqual(ht.get("R-14"), 999)
        self.assertEqual(ht.remove("R-14"), 999)
        self.assertIsNone(ht.get("R-14"))

    def test_bst_sorted_inorder(self) -> None:
        bst: BinarySearchTree[str, str] = BinarySearchTree()
        for code in ("Old-DLD", "CS-1", "ENG-1", "MS-1"):
            bst.insert(code, code)
        self.assertEqual(list(bst.inorder()), ["CS-1", "ENG-1", "MS-1", "Old-DLD"])
        self.assertEqual(bst.search("CS-1"), "CS-1")
        self.assertIsNone(bst.search("NOPE"))

    def test_min_heap_priority_order(self) -> None:
        heap: MinHeap[int] = MinHeap()
        with self.assertRaises(IndexError):
            heap.pop()
        for val in (40, 70, 45, 50, 40, 12):
            heap.push(val)
        self.assertEqual(heap.peek(), 12)
        popped = [heap.pop() for _ in range(len(heap))]
        self.assertEqual(popped, [12, 40, 40, 45, 50, 70])

    def test_conflict_graph_bfs_and_coloring(self) -> None:
        g: ConflictGraph[str] = ConflictGraph()
        g.add_edge("A", "B")
        g.add_edge("B", "C")
        g.add_edge("A", "C")
        g.add_edge("C", "D")
        self.assertTrue(g.has_edge("A", "B"))
        self.assertEqual(g.degree("C"), 3)
        bfs_order = list(g.bfs("A"))
        self.assertEqual(set(bfs_order), {"A", "B", "C", "D"})

        colors = g.welsh_powell_coloring()
        # No adjacent vertices may share a color
        for u in g.vertices():
            for v in g.neighbors(u):
                self.assertNotEqual(colors.get(u), colors.get(v))

    def test_trie_prefix_search(self) -> None:
        trie: Trie[str] = Trie()
        trie.insert("Dr. Aqsa Nazir", "Dr. Aqsa Nazir")
        trie.insert("Dr. Muhammad Nawaz", "Dr. Muhammad Nawaz")
        trie.insert("CS-1", "CS-1")
        matches = list(trie.starts_with("Dr. Aq"))
        self.assertEqual(matches, ["Dr. Aqsa Nazir"])
        self.assertEqual(len(trie.starts_with("Dr.")), 2)

    def test_store_starts_empty_until_admin_enters_data(self) -> None:
        """Empty start: no sections, no timetable, all rooms Available."""
        store = CampusDataStore()
        self.assertEqual(store.total_entered_sections, 0)
        self.assertEqual(store.total_sections, 0)
        self.assertEqual(len(store.sections_sample), 0)
        self.assertEqual(store.entered_sections, [])
        self.assertIsNone(store.timetable_report)
        self.assertEqual(store.scheduled_classes_count, 0)
        self.assertEqual(len(store.todays_schedule), 0)
        self.assertEqual(store.total_classrooms, 32)
        self.assertEqual(store.available_classrooms_count, 32)
        self.assertEqual(store.occupied_classrooms_count, 0)
        self.assertTrue(all(r.status == "Available" for r in store.classrooms))
        self.assertTrue(store.room_change_queue.is_empty())
        self.assertTrue(store.undo_stack.is_empty())
        self.assertEqual(len(store.recent_room_changes), 0)
        # Catalog data for the entry form is still available.
        self.assertEqual(store.total_teachers, 64)
        self.assertEqual(len(store.teachers_sample), 64)

    def test_entered_section_shows_then_room_occupied_after_generate(self) -> None:
        store = CampusDataStore()
        store.add_entered_section(
            SectionSpec(
                "BSAI-3B", "BSAI", "Artificial Intelligence", 3, 40,
                "Morning", ("Data Structures",),
            )
        )
        # Entered section shows up, but no room is assigned yet.
        self.assertEqual(store.total_sections, 1)
        self.assertEqual([row[0] for row in store.sections_sample], ["BSAI-3B"])
        self.assertEqual(store.occupied_classrooms_count, 0)
        self.assertEqual(store.available_classrooms_count, 32)

        # Generating/assigning the timetable occupies the assigned room.
        report = store.regenerate_timetable(seed=7)
        self.assertTrue(report.is_valid)
        self.assertGreater(report.scheduled_count, 0)
        self.assertEqual(store.scheduled_classes_count, report.scheduled_count)
        self.assertGreaterEqual(store.occupied_classrooms_count, 1)
        occupied = [r for r in store.classrooms if r.status == "Occupied"]
        self.assertTrue(all("BSAI-3B" in r.current_class for r in occupied))
        self.assertEqual(
            store.available_classrooms_count + store.occupied_classrooms_count, 32
        )
        store.clear_entered_sections()

    def test_campus_store_fifo_queue_and_lifo_undo(self) -> None:
        # Empty start: the admin enters a section and generates first,
        # then creates a room-change request herself (FIFO queue).
        store = CampusDataStore()
        store.add_entered_section(
            SectionSpec(
                "BSAI-3B", "BSAI", "Artificial Intelligence", 3, 40,
                "Morning", ("Data Structures",),
            )
        )
        store.regenerate_timetable(seed=7)
        occupied = next(r for r in store.classrooms if r.status == "Occupied")
        free = next(
            r for r in store.classrooms
            if r.status == "Available" and r.capacity >= 40
        )
        store.enqueue_room_change(
            previous_room=occupied.code,
            new_room=free.code,
            teacher="Test Teacher",
            subject="Data Structures",
            reason="FIFO test request",
        )
        initial_avail = store.available_classrooms_count
        initial_changes = len(store.recent_room_changes)
        queued_req = store.room_change_queue.peek()

        # Dequeue FIFO request
        processed = store.process_next_queued_room_change()
        self.assertIsNotNone(processed)
        self.assertEqual(processed.previous_room, queued_req.previous_room)
        self.assertEqual(processed.new_room, queued_req.new_room)
        self.assertEqual(store.get_classroom(queued_req.previous_room).status, "Available")
        self.assertEqual(store.get_classroom(queued_req.new_room).status, "Occupied")
        self.assertEqual(len(store.recent_room_changes), initial_changes + 1)
        self.assertTrue(store.room_change_queue.is_empty())

        # Undo via LIFO Stack
        reverted = store.undo_last_room_change()
        self.assertIsNotNone(reverted)
        self.assertEqual(store.get_classroom(queued_req.previous_room).status, "Occupied")
        self.assertEqual(store.get_classroom(queued_req.new_room).status, "Available")
        self.assertEqual(store.available_classrooms_count, initial_avail)
        self.assertEqual(len(store.recent_room_changes), initial_changes)
        store.clear_entered_sections()

    def test_class_entry_ledger_applies_dsa_rules(self) -> None:
        from app.dsa.class_ledger import ClassEntryLedger

        ledger = ClassEntryLedger()
        first = SectionSpec("BSCS-2A", "BSCS", "Computer Science", 2, 40, "Morning", ("DSA", "OOP"))
        second = SectionSpec("BSAI-2A", "BSAI", "Artificial Intelligence", 2, 25, "Morning", ("DSA", "AI"))
        updated = SectionSpec("BSCS-2A", "BSCS", "Computer Science", 2, 55, "Morning", ("DSA", "OOP"))

        ledger.submit(first)
        ledger.submit(second)
        self.assertTrue(ledger.intake.is_empty())
        self.assertEqual(ledger.processed_fifo, 2)
        self.assertEqual(ledger.order.head.data.code, "BSCS-2A")
        self.assertEqual(ledger.order.tail.data.code, "BSAI-2A")
        self.assertEqual([spec.code for spec in ledger.in_code_order()], ["BSAI-2A", "BSCS-2A"])
        self.assertEqual(ledger.by_code.get("BSCS-2A").strength, 40)
        self.assertEqual(ledger.smallest_section().code, "BSAI-2A")
        self.assertTrue(ledger.clash_graph.has_edge("BSCS-2A", "BSAI-2A"))
        self.assertNotEqual(
            ledger.clash_group("BSCS-2A"),
            ledger.clash_group("BSAI-2A"),
        )
        self.assertEqual([spec.code for spec in ledger.search("computer")], ["BSCS-2A"])

        ledger.submit(updated)
        self.assertEqual(len(ledger), 2)
        self.assertEqual(ledger.by_code.get("BSCS-2A").strength, 55)
        self.assertEqual([spec.code for spec in ledger.in_entry_order()], ["BSCS-2A", "BSAI-2A"])
        self.assertEqual(ledger.in_entry_order()[0].strength, 55)

        undone = ledger.undo()
        self.assertEqual(undone.action, "replace")
        self.assertEqual(ledger.by_code.get("BSCS-2A").strength, 40)

        ledger.undo()
        ledger.undo()
        self.assertEqual(len(ledger), 0)
        self.assertIsNone(ledger.undo())
        self.assertTrue(ledger.strength_heap.is_empty())
        self.assertIsNone(ledger.sorted_index.root)

    def test_store_entered_sections_follow_the_ledger(self) -> None:
        store = CampusDataStore()
        spec = SectionSpec("BSSE-1A", "BSSE", "Software Engineering", 1, 30, "Morning", ("OOP",))
        store.add_entered_section(spec)
        self.assertEqual(store.total_entered_sections, 1)
        self.assertEqual(store.entered_sections[0].code, "BSSE-1A")
        store.add_entered_section(
            SectionSpec("BSSE-1A", "BSSE", "Software Engineering", 1, 33, "Morning", ("OOP",))
        )
        self.assertEqual(store.total_entered_sections, 1)
        self.assertEqual(store.entered_sections[0].strength, 33)
        store.clear_entered_sections()
        self.assertEqual(store.total_entered_sections, 0)


if __name__ == "__main__":
    unittest.main()
