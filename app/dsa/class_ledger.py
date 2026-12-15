"""Register of sections saved from Class Data Entry.

Every save is enqueued, then dequeued FIFO into structures that keep their
own rules:

- Queue: only the front can leave, so arrival order is preserved
- Hash table: one record per section code (re-save updates the same key)
- Singly linked list: head/tail entry order; an update replaces the node in place
- Binary search tree: codes stay ordered (left < parent < right)
- Trie: prefix search over code, department, and program
- Stack: last committed change is the only one that can be undone (LIFO)
- Doubly linked list: commit history, newest at the tail
- Min-heap: smallest student strength is always at the root
- Conflict graph: an edge means two sections share a subject; Welsh-Powell
  coloring gives each section a clash group so neighbors never share a color
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from app.data.fall_2026_data import SectionSpec
from app.dsa.structures import (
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

LEDGER_PATH = Path(__file__).resolve().parent.parent / "data" / "entered_sections.json"


def _spec_to_dict(spec: SectionSpec) -> dict:
    return asdict(spec)


def _spec_from_dict(d: dict) -> SectionSpec:
    return SectionSpec(**d)


@dataclass(frozen=True)
class LedgerOp:
    """One committed change, stored on the undo stack."""

    action: str  # "insert" or "replace"
    current: SectionSpec
    previous: SectionSpec | None = None


class ClassEntryLedger:
    """DSA-backed store for sections typed in Class Data Entry."""

    def __init__(self) -> None:
        self.processed_fifo = 0
        self._reset()

    def _reset(self) -> None:
        self.by_code: HashTable[str, SectionSpec] = HashTable(capacity=67)
        self.order: SinglyLinkedList[SectionSpec] = SinglyLinkedList()
        self.sorted_index: BinarySearchTree[str, SectionSpec] = BinarySearchTree()
        self.search_trie: Trie[str] = Trie()
        self.intake: Queue[SectionSpec] = Queue()
        self.undo_stack: Stack[LedgerOp] = Stack()
        self.history: DoublyLinkedList[SectionSpec] = DoublyLinkedList()
        self.strength_heap: MinHeap[SectionSpec] = MinHeap(
            key=lambda spec: (spec.strength, spec.code)
        )
        self.clash_graph: ConflictGraph[str] = ConflictGraph()
        self.clash_colors: HashTable[str, int] = HashTable(capacity=67)

    def submit(self, spec: SectionSpec) -> None:
        """Accept one section from Class Data Entry and commit it immediately."""
        self.intake.enqueue(spec)
        self.flush()

    def flush(self) -> int:
        """Dequeue every waiting section in FIFO order and commit it."""
        committed = 0
        while not self.intake.is_empty():
            spec = self.intake.dequeue()
            self._commit(spec)
            self.processed_fifo += 1
            committed += 1
        return committed

    def _commit(self, spec: SectionSpec) -> None:
        previous = self.by_code.get(spec.code)
        if previous is None:
            self.order.append(spec)
            self.undo_stack.push(LedgerOp("insert", spec, None))
        else:
            replaced = self.order.replace_first(lambda item: item.code == spec.code, spec)
            if not replaced:
                self.order.append(spec)
            self.undo_stack.push(LedgerOp("replace", spec, previous))
        self.by_code.put(spec.code, spec)
        self.sorted_index.insert(spec.code, spec)
        self.history.insert_back(spec)
        self._rebuild_derived()

    def _rebuild_derived(self) -> None:
        """Rebuild trie, heap, and clash graph from the linked-list order."""
        self.search_trie = Trie()
        self.strength_heap = MinHeap(key=lambda spec: (spec.strength, spec.code))
        self.clash_graph = ConflictGraph()

        specs = list(self.order)
        for spec in specs:
            self.search_trie.insert(spec.code, spec.code)
            self.search_trie.insert(spec.department, spec.code)
            self.search_trie.insert(spec.program, spec.code)
            self.search_trie.insert(f"sem {spec.semester}", spec.code)
            self.strength_heap.push(spec)
            self.clash_graph.add_vertex(spec.code)

        for index, left in enumerate(specs):
            left_subjects = set(left.subjects)
            for right in specs[index + 1 :]:
                if left_subjects.intersection(right.subjects):
                    self.clash_graph.add_edge(left.code, right.code)

        self.clash_colors = self.clash_graph.welsh_powell_coloring()

    def undo(self) -> LedgerOp | None:
        """Pop the latest commit (LIFO) and restore the previous structures."""
        if self.undo_stack.is_empty():
            return None
        op = self.undo_stack.pop()
        if op.action == "insert":
            self.by_code.remove(op.current.code)
            self.order.delete_first(lambda item: item.code == op.current.code)
            self.sorted_index.delete(op.current.code)
        else:
            previous = op.previous
            if previous is None:
                return op
            self.by_code.put(previous.code, previous)
            replaced = self.order.replace_first(
                lambda item: item.code == previous.code, previous
            )
            if not replaced:
                self.order.append(previous)
            self.sorted_index.insert(previous.code, previous)
        if not self.history.is_empty():
            self.history.remove_back()
        self._rebuild_derived()
        return op

    def clear(self) -> None:
        """Drop every entered section and reset every structure."""
        self._reset()
        self.processed_fifo = 0

    # ------------------------------------------------------------------ persistence
    def save_to_disk(self) -> None:
        """Persist all entered sections to JSON so they survive app restart."""
        LEDGER_PATH.parent.mkdir(parents=True, exist_ok=True)
        data = [_spec_to_dict(s) for s in self.in_entry_order()]
        LEDGER_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load_from_disk(self) -> int:
        """Load previously saved sections from JSON. Returns count loaded."""
        if not LEDGER_PATH.exists():
            return 0
        try:
            raw = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return 0
        count = 0
        for item in raw:
            if "subjects" in item and isinstance(item["subjects"], list):
                item["subjects"] = tuple(item["subjects"])
            try:
                self.submit(_spec_from_dict(item))
                count += 1
            except Exception:
                continue
        return count

    def __len__(self) -> int:
        return len(self.by_code)

    def in_entry_order(self) -> list[SectionSpec]:
        """Singly linked list from head (first saved) to tail (last saved)."""
        return list(self.order)

    def in_code_order(self) -> list[SectionSpec]:
        """BST in-order walk: section codes in sorted order."""
        return list(self.sorted_index.inorder())

    def in_strength_order(self) -> list[SectionSpec]:
        """Pop a copy of the min-heap so the stored heap root stays intact."""
        copy: MinHeap[SectionSpec] = MinHeap(key=lambda spec: (spec.strength, spec.code))
        for spec in self.order:
            copy.push(spec)
        ordered: list[SectionSpec] = []
        while not copy.is_empty():
            ordered.append(copy.pop())
        return ordered

    def search(self, query: str) -> list[SectionSpec]:
        """Hash lookup, then trie prefixes, then a linked-list scan for a fragment.

        A blank query returns BST order. "BSCS" hits the trie. "2B" is not a
        prefix of the stored code, so the list scan still finds BSCS-2B.
        """
        text = query.strip()
        if not text:
            return self.in_code_order()

        found: list[SectionSpec] = []
        seen: set[str] = set()
        exact = self.by_code.get(text)
        if exact is None:
            exact = self.by_code.get(text.upper())
        if exact is not None:
            found.append(exact)
            seen.add(exact.code)

        for code in self.search_trie.starts_with(text):
            spec = self.by_code.get(code)
            if spec is not None and code not in seen:
                found.append(spec)
                seen.add(code)

        needle = text.lower()
        for spec in self.order:
            if spec.code in seen:
                continue
            haystack = " ".join(
                (
                    spec.code,
                    spec.program,
                    spec.department,
                    spec.shift,
                    f"sem {spec.semester}",
                    " ".join(spec.subjects),
                )
            ).lower()
            if needle in haystack:
                found.append(spec)
                seen.add(spec.code)
        return found

    def clash_group(self, code: str) -> int | None:
        color = self.clash_colors.get(code)
        if color is None:
            return None
        return color + 1

    def smallest_section(self) -> SectionSpec | None:
        if self.strength_heap.is_empty():
            return None
        return self.strength_heap.peek()
