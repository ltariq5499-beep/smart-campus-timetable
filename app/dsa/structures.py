"""Pure Python pointer-based and rule-enforcing Data Structures (DSA).

Implemented structures:
- SinglyLinkedList (head/tail pointers, O(1) append/prepend, pointer traversal)
- DoublyLinkedList (head/tail + prev/next pointers, bidirectional traversal)
- Queue (FIFO using linked nodes with front & rear pointers, O(1) enqueue/dequeue)
- Stack (LIFO using linked nodes with top pointer, O(1) push/pop)
- HashTable (separate chaining using SinglyLinkedList buckets, polynomial hash)
- BinarySearchTree (ordered left/right node links with iterative in-order traversal)
- MinHeap (binary min-heap with sift-up & sift-down priority invariants)
- ConflictGraph (adjacency-list graph via HashTable + SinglyLinkedList, BFS & Welsh-Powell coloring)
- Trie (prefix tree for fast O(L) prefix search across faculty, rooms, courses, sections)
"""

from collections.abc import Callable, Iterator
from typing import Generic, TypeVar

T = TypeVar("T")
K = TypeVar("K")
V = TypeVar("V")


class SinglyNode(Generic[T]):
    """Node for Singly Linked List, Queue, and Stack."""

    __slots__ = ("data", "next")

    def __init__(self, data: T, next_node: "SinglyNode[T] | None" = None) -> None:
        self.data: T = data
        self.next: SinglyNode[T] | None = next_node


class DoublyNode(Generic[T]):
    """Node for Doubly Linked List with prev and next pointers."""

    __slots__ = ("data", "prev", "next")

    def __init__(
        self,
        data: T,
        prev_node: "DoublyNode[T] | None" = None,
        next_node: "DoublyNode[T] | None" = None,
    ) -> None:
        self.data: T = data
        self.prev: DoublyNode[T] | None = prev_node
        self.next: DoublyNode[T] | None = next_node


class SinglyLinkedList(Generic[T]):
    """Singly Linked List maintaining head, tail, and size invariants."""

    def __init__(self) -> None:
        self.head: SinglyNode[T] | None = None
        self.tail: SinglyNode[T] | None = None
        self._size: int = 0

    def is_empty(self) -> bool:
        return self.head is None

    def append(self, data: T) -> None:
        """Insert at tail in O(1) time."""
        node = SinglyNode(data)
        if self.tail is None:
            self.head = node
            self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self._size += 1

    def prepend(self, data: T) -> None:
        """Insert at head in O(1) time."""
        node = SinglyNode(data, self.head)
        self.head = node
        if self.tail is None:
            self.tail = node
        self._size += 1

    def find(self, predicate: Callable[[T], bool]) -> T | None:
        """Linear traversal returning first matching item or None."""
        curr = self.head
        while curr is not None:
            if predicate(curr.data):
                return curr.data
            curr = curr.next
        return None

    def delete_first(self, predicate: Callable[[T], bool]) -> T | None:
        """Delete first node matching predicate and relink pointers in O(n)."""
        prev: SinglyNode[T] | None = None
        curr = self.head
        while curr is not None:
            if predicate(curr.data):
                if prev is None:
                    self.head = curr.next
                else:
                    prev.next = curr.next
                if curr is self.tail:
                    self.tail = prev
                self._size -= 1
                return curr.data
            prev = curr
            curr = curr.next
        return None

    def replace_first(self, predicate: Callable[[T], bool], data: T) -> bool:
        """Replace the first matching node's data in place, keeping pointer links."""
        curr = self.head
        while curr is not None:
            if predicate(curr.data):
                curr.data = data
                return True
            curr = curr.next
        return False

    def filter(self, predicate: Callable[[T], bool]) -> "SinglyLinkedList[T]":
        """Return a new SinglyLinkedList containing items satisfying predicate."""
        result: SinglyLinkedList[T] = SinglyLinkedList()
        curr = self.head
        while curr is not None:
            if predicate(curr.data):
                result.append(curr.data)
            curr = curr.next
        return result

    def __iter__(self) -> Iterator[T]:
        curr = self.head
        while curr is not None:
            yield curr.data
            curr = curr.next

    def __len__(self) -> int:
        return self._size


class DoublyLinkedList(Generic[T]):
    """Doubly Linked List supporting O(1) front/back operations and reverse traversal."""

    def __init__(self) -> None:
        self.head: DoublyNode[T] | None = None
        self.tail: DoublyNode[T] | None = None
        self._size: int = 0

    def is_empty(self) -> bool:
        return self.head is None

    def insert_front(self, data: T) -> DoublyNode[T]:
        """Insert at head in O(1) time."""
        node = DoublyNode(data, prev_node=None, next_node=self.head)
        if self.head is not None:
            self.head.prev = node
        else:
            self.tail = node
        self.head = node
        self._size += 1
        return node

    def insert_back(self, data: T) -> DoublyNode[T]:
        """Insert at tail in O(1) time."""
        node = DoublyNode(data, prev_node=self.tail, next_node=None)
        if self.tail is not None:
            self.tail.next = node
        else:
            self.head = node
        self.tail = node
        self._size += 1
        return node

    def remove_back(self) -> T:
        """Remove and return tail item in O(1) time and relink the new tail."""
        if self.tail is None:
            raise IndexError("DoublyLinkedList is empty")
        data = self.tail.data
        self.tail = self.tail.prev
        if self.tail is not None:
            self.tail.next = None
        else:
            self.head = None
        self._size -= 1
        return data

    def remove_front(self) -> T:
        """Remove and return head item in O(1) time."""
        if self.head is None:
            raise IndexError("DoublyLinkedList is empty")
        data = self.head.data
        self.head = self.head.next
        if self.head is not None:
            self.head.prev = None
        else:
            self.tail = None
        self._size -= 1
        return data

    def iter_forward(self) -> Iterator[T]:
        curr = self.head
        while curr is not None:
            yield curr.data
            curr = curr.next

    def iter_backward(self) -> Iterator[T]:
        curr = self.tail
        while curr is not None:
            yield curr.data
            curr = curr.prev

    def __iter__(self) -> Iterator[T]:
        return self.iter_forward()

    def __len__(self) -> int:
        return self._size


class Queue(Generic[T]):
    """Strict FIFO Queue implemented with linked nodes (front and rear pointers)."""

    def __init__(self) -> None:
        self.front: SinglyNode[T] | None = None
        self.rear: SinglyNode[T] | None = None
        self._size: int = 0

    def is_empty(self) -> bool:
        return self.front is None

    def enqueue(self, item: T) -> None:
        """Add item to rear of queue in O(1) time."""
        node = SinglyNode(item)
        if self.rear is None:
            self.front = node
            self.rear = node
        else:
            self.rear.next = node
            self.rear = node
        self._size += 1

    def dequeue(self) -> T:
        """Remove and return front item (FIFO) in O(1) time."""
        if self.front is None:
            raise IndexError("Queue underflow: cannot dequeue from empty Queue")
        item = self.front.data
        self.front = self.front.next
        if self.front is None:
            self.rear = None
        self._size -= 1
        return item

    def peek(self) -> T:
        """Inspect front item without removing."""
        if self.front is None:
            raise IndexError("Queue is empty")
        return self.front.data

    def __iter__(self) -> Iterator[T]:
        curr = self.front
        while curr is not None:
            yield curr.data
            curr = curr.next

    def __len__(self) -> int:
        return self._size


class Stack(Generic[T]):
    """Strict LIFO Stack implemented with linked nodes (top pointer)."""

    def __init__(self) -> None:
        self.top: SinglyNode[T] | None = None
        self._size: int = 0

    def is_empty(self) -> bool:
        return self.top is None

    def push(self, item: T) -> None:
        """Push item onto top of stack in O(1) time."""
        self.top = SinglyNode(item, self.top)
        self._size += 1

    def pop(self) -> T:
        """Pop and return top item (LIFO) in O(1) time."""
        if self.top is None:
            raise IndexError("Stack underflow: cannot pop from empty Stack")
        item = self.top.data
        self.top = self.top.next
        self._size -= 1
        return item

    def peek(self) -> T:
        """Inspect top item without removing."""
        if self.top is None:
            raise IndexError("Stack is empty")
        return self.top.data

    def __iter__(self) -> Iterator[T]:
        curr = self.top
        while curr is not None:
            yield curr.data
            curr = curr.next

    def __len__(self) -> int:
        return self._size


class _KeyValuePair(Generic[K, V]):
    __slots__ = ("key", "value")

    def __init__(self, key: K, value: V) -> None:
        self.key = key
        self.value = value


class HashTable(Generic[K, V]):
    """Hash Table with separate chaining via SinglyLinkedList buckets."""

    def __init__(self, capacity: int = 31) -> None:
        self._capacity = max(7, capacity)
        self._buckets: list[SinglyLinkedList[_KeyValuePair[K, V]]] = [
            SinglyLinkedList() for _ in range(self._capacity)
        ]
        self._size = 0

    def _index(self, key: K) -> int:
        if isinstance(key, str):
            h = 0
            for ch in key:
                h = (h * 31 + ord(ch)) % self._capacity
            return h
        return abs(hash(key)) % self._capacity

    def put(self, key: K, value: V) -> None:
        """Insert or update key -> value pair."""
        bucket = self._buckets[self._index(key)]
        existing = bucket.find(lambda pair: pair.key == key)
        if existing is not None:
            existing.value = value
            return
        bucket.append(_KeyValuePair(key, value))
        self._size += 1

    def get(self, key: K, default: V | None = None) -> V | None:
        """Lookup key in O(1) average time."""
        bucket = self._buckets[self._index(key)]
        found = bucket.find(lambda pair: pair.key == key)
        return found.value if found is not None else default

    def contains(self, key: K) -> bool:
        """Check key membership in O(1) average time."""
        bucket = self._buckets[self._index(key)]
        return bucket.find(lambda pair: pair.key == key) is not None

    def remove(self, key: K) -> V | None:
        """Remove key from bucket chain if present."""
        bucket = self._buckets[self._index(key)]
        removed = bucket.delete_first(lambda pair: pair.key == key)
        if removed is not None:
            self._size -= 1
            return removed.value
        return None

    def keys(self) -> SinglyLinkedList[K]:
        out: SinglyLinkedList[K] = SinglyLinkedList()
        for bucket in self._buckets:
            for pair in bucket:
                out.append(pair.key)
        return out

    def values(self) -> SinglyLinkedList[V]:
        out: SinglyLinkedList[V] = SinglyLinkedList()
        for bucket in self._buckets:
            for pair in bucket:
                out.append(pair.value)
        return out

    def items(self) -> SinglyLinkedList[tuple[K, V]]:
        out: SinglyLinkedList[tuple[K, V]] = SinglyLinkedList()
        for bucket in self._buckets:
            for pair in bucket:
                out.append((pair.key, pair.value))
        return out

    def __len__(self) -> int:
        return self._size


class BSTNode(Generic[K, V]):
    """Binary Search Tree node."""

    __slots__ = ("key", "value", "left", "right")

    def __init__(self, key: K, value: V) -> None:
        self.key: K = key
        self.value: V = value
        self.left: BSTNode[K, V] | None = None
        self.right: BSTNode[K, V] | None = None


class BinarySearchTree(Generic[K, V]):
    """Binary Search Tree for sorted campus entity ordering and lookup."""

    def __init__(self) -> None:
        self.root: BSTNode[K, V] | None = None
        self._size: int = 0

    def insert(self, key: K, value: V) -> None:
        if self.root is None:
            self.root = BSTNode(key, value)
            self._size += 1
            return

        curr = self.root
        while curr is not None:
            if key < curr.key:
                if curr.left is None:
                    curr.left = BSTNode(key, value)
                    self._size += 1
                    return
                curr = curr.left
            elif key > curr.key:
                if curr.right is None:
                    curr.right = BSTNode(key, value)
                    self._size += 1
                    return
                curr = curr.right
            else:
                curr.value = value
                return

    def search(self, key: K) -> V | None:
        curr = self.root
        while curr is not None:
            if key < curr.key:
                curr = curr.left
            elif key > curr.key:
                curr = curr.right
            else:
                return curr.value
        return None

    def delete(self, key: K) -> bool:
        """Delete a key and restore the BST order (left < parent < right)."""
        self.root, removed = self._delete_node(self.root, key)
        if removed:
            self._size -= 1
        return removed

    def _delete_node(
        self, node: BSTNode[K, V] | None, key: K
    ) -> tuple[BSTNode[K, V] | None, bool]:
        if node is None:
            return None, False
        if key < node.key:
            node.left, removed = self._delete_node(node.left, key)
            return node, removed
        if key > node.key:
            node.right, removed = self._delete_node(node.right, key)
            return node, removed
        if node.left is None:
            return node.right, True
        if node.right is None:
            return node.left, True
        successor = node.right
        while successor.left is not None:
            successor = successor.left
        node.key = successor.key
        node.value = successor.value
        node.right, _removed = self._delete_node(node.right, successor.key)
        return node, True

    def inorder(self) -> SinglyLinkedList[V]:
        """Return values in sorted ascending key order via iterative in-order traversal."""
        result: SinglyLinkedList[V] = SinglyLinkedList()
        stack: Stack[BSTNode[K, V]] = Stack()
        curr = self.root
        while curr is not None or not stack.is_empty():
            while curr is not None:
                stack.push(curr)
                curr = curr.left
            node = stack.pop()
            result.append(node.value)
            curr = node.right
        return result

    def __len__(self) -> int:
        return self._size


class MinHeap(Generic[T]):
    """Binary Min-Heap enforcing strict parent <= child heap-order invariant."""

    def __init__(self, key: Callable[[T], object] | None = None) -> None:
        self._heap: list[tuple[object, int, T]] = []
        self._counter = 0
        self._key = key

    def is_empty(self) -> bool:
        return len(self._heap) == 0

    def push(self, item: T) -> None:
        """Insert item and restore heap order via sift-up in O(log n)."""
        priority = self._key(item) if self._key is not None else item
        self._heap.append((priority, self._counter, item))
        self._counter += 1
        self._sift_up(len(self._heap) - 1)

    def pop(self) -> T:
        """Remove and return minimum-priority item via sift-down in O(log n)."""
        if not self._heap:
            raise IndexError("Heap underflow: cannot pop from empty MinHeap")
        root_item = self._heap[0][2]
        last = self._heap.pop()
        if self._heap:
            self._heap[0] = last
            self._sift_down(0)
        return root_item

    def peek(self) -> T:
        """Inspect minimum-priority item in O(1)."""
        if not self._heap:
            raise IndexError("MinHeap is empty")
        return self._heap[0][2]

    def _sift_up(self, idx: int) -> None:
        while idx > 0:
            parent = (idx - 1) // 2
            if self._cmp_key(idx) < self._cmp_key(parent):
                self._heap[idx], self._heap[parent] = self._heap[parent], self._heap[idx]
                idx = parent
            else:
                break

    def _sift_down(self, idx: int) -> None:
        n = len(self._heap)
        while True:
            smallest = idx
            left = 2 * idx + 1
            right = 2 * idx + 2
            if left < n and self._cmp_key(left) < self._cmp_key(smallest):
                smallest = left
            if right < n and self._cmp_key(right) < self._cmp_key(smallest):
                smallest = right
            if smallest == idx:
                break
            self._heap[idx], self._heap[smallest] = self._heap[smallest], self._heap[idx]
            idx = smallest

    def _cmp_key(self, idx: int) -> tuple[object, int]:
        return (self._heap[idx][0], self._heap[idx][1])

    def __len__(self) -> int:
        return len(self._heap)


class ConflictGraph(Generic[K]):
    """Undirected Adjacency-List Graph backed by HashTable & SinglyLinkedList.

    Models timetable conflict edges (shared section or shared faculty) and
    supports BFS traversal and Welsh-Powell degree-ordered graph coloring.
    """

    def __init__(self, capacity: int = 127) -> None:
        self._adj: HashTable[K, SinglyLinkedList[K]] = HashTable(capacity=capacity)
        self._edge_count: int = 0

    def add_vertex(self, vertex: K) -> None:
        if not self._adj.contains(vertex):
            self._adj.put(vertex, SinglyLinkedList())

    def add_edge(self, u: K, v: K) -> None:
        if u == v:
            return
        self.add_vertex(u)
        self.add_vertex(v)
        u_neighbors = self._adj.get(u)
        v_neighbors = self._adj.get(v)
        if u_neighbors is not None and u_neighbors.find(lambda x: x == v) is None:
            u_neighbors.append(v)
            if v_neighbors is not None:
                v_neighbors.append(u)
            self._edge_count += 1

    def has_edge(self, u: K, v: K) -> bool:
        neighbors = self._adj.get(u)
        if neighbors is None:
            return False
        return neighbors.find(lambda x: x == v) is not None

    def neighbors(self, vertex: K) -> SinglyLinkedList[K]:
        found = self._adj.get(vertex)
        return found if found is not None else SinglyLinkedList()

    def degree(self, vertex: K) -> int:
        return len(self.neighbors(vertex))

    def vertices(self) -> SinglyLinkedList[K]:
        return self._adj.keys()

    def edge_count(self) -> int:
        return self._edge_count

    def bfs(self, start: K) -> SinglyLinkedList[K]:
        """Breadth-First Search traversal from start vertex using strict Queue."""
        order: SinglyLinkedList[K] = SinglyLinkedList()
        if not self._adj.contains(start):
            return order
        visited: HashTable[K, bool] = HashTable(capacity=max(31, len(self._adj) * 2 + 1))
        q: Queue[K] = Queue()
        visited.put(start, True)
        q.enqueue(start)
        while not q.is_empty():
            curr = q.dequeue()
            order.append(curr)
            for nxt in self.neighbors(curr):
                if not visited.contains(nxt):
                    visited.put(nxt, True)
                    q.enqueue(nxt)
        return order

    def welsh_powell_coloring(self) -> HashTable[K, int]:
        """Greedy Graph Coloring ordered by descending vertex degree via MinHeap."""
        heap: MinHeap[tuple[int, K]] = MinHeap()
        for v in self.vertices():
            heap.push((-self.degree(v), v))

        colors: HashTable[K, int] = HashTable(capacity=max(31, len(self._adj) * 2 + 1))
        while not heap.is_empty():
            _, vertex = heap.pop()
            used_colors: HashTable[int, bool] = HashTable(capacity=31)
            for nb in self.neighbors(vertex):
                c = colors.get(nb)
                if c is not None:
                    used_colors.put(c, True)
            color = 0
            while used_colors.contains(color):
                color += 1
            colors.put(vertex, color)
        return colors

    def __len__(self) -> int:
        return len(self._adj)


class TrieNode:
    """Prefix-tree node storing character transitions in a HashTable."""

    __slots__ = ("children", "is_end", "payloads")

    def __init__(self) -> None:
        self.children: HashTable[str, "TrieNode"] = HashTable(capacity=11)
        self.is_end: bool = False
        self.payloads: SinglyLinkedList[object] = SinglyLinkedList()


class Trie(Generic[V]):
    """Prefix Tree (Trie) for O(L) prefix autocomplete over campus entities."""

    def __init__(self) -> None:
        self.root = TrieNode()
        self._size = 0

    def insert(self, key: str, value: V) -> None:
        normalized = key.strip().lower()
        if not normalized:
            return
        curr = self.root
        for ch in normalized:
            nxt = curr.children.get(ch)
            if nxt is None:
                nxt = TrieNode()
                curr.children.put(ch, nxt)
            curr = nxt
        if not curr.is_end:
            curr.is_end = True
            self._size += 1
        if curr.payloads.find(lambda existing: existing == value) is None:
            curr.payloads.append(value)

    def search(self, key: str) -> SinglyLinkedList[V]:
        node = self._walk(key)
        if node is None or not node.is_end:
            return SinglyLinkedList()
        out: SinglyLinkedList[V] = SinglyLinkedList()
        for item in node.payloads:
            out.append(item)  # type: ignore[arg-type]
        return out

    def starts_with(self, prefix: str, limit: int = 50) -> SinglyLinkedList[V]:
        out: SinglyLinkedList[V] = SinglyLinkedList()
        node = self._walk(prefix)
        if node is None:
            return out
        stack: Stack[TrieNode] = Stack()
        stack.push(node)
        while not stack.is_empty() and len(out) < limit:
            curr = stack.pop()
            if curr.is_end:
                for item in curr.payloads:
                    if len(out) >= limit:
                        break
                    if out.find(lambda x: x == item) is None:
                        out.append(item)  # type: ignore[arg-type]
            for child in curr.children.values():
                stack.push(child)
        return out

    def _walk(self, text: str) -> TrieNode | None:
        curr = self.root
        for ch in text.strip().lower():
            nxt = curr.children.get(ch)
            if nxt is None:
                return None
            curr = nxt
        return curr

    def __len__(self) -> int:
        return self._size
