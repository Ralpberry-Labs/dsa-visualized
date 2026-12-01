"""Core data structures, each with a clean reference implementation and a
trace function that records the steps shown in the topic pages.

Every trace function returns (headers, rows) where rows is a list of lists of
strings. tools/build.py turns them into Markdown tables.
"""

from collections import deque


def fmt(value):
    """Compact, stable text for lists, None and booleans in trace tables."""
    if value is None:
        return "None"
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(fmt(v) for v in value) + "]"
    if isinstance(value, str):
        return value
    return str(value)


# ---------------------------------------------------------------- arrays ---

class DynamicArray:
    """A growable array that doubles its capacity when full."""

    def __init__(self):
        self.capacity = 1
        self.size = 0
        self.data = [None] * self.capacity

    def append(self, value):
        copies = 0
        if self.size == self.capacity:
            copies = self._resize(2 * self.capacity)
        self.data[self.size] = value
        self.size += 1
        return copies

    def _resize(self, new_capacity):
        new_data = [None] * new_capacity
        for i in range(self.size):  # copy every existing element
            new_data[i] = self.data[i]
        self.data = new_data
        self.capacity = new_capacity
        return self.size

    def __getitem__(self, index):
        if not 0 <= index < self.size:
            raise IndexError("index out of range")
        return self.data[index]

    def __len__(self):
        return self.size


def trace_dynamic_array(values):
    arr = DynamicArray()
    headers = ["Step", "append", "Resize?", "Elements copied", "Capacity", "Size", "Buffer"]
    rows = []
    total = 0
    for step, v in enumerate(values, 1):
        old_cap = arr.capacity
        copies = arr.append(v)
        total += copies
        resized = f"yes, {old_cap} -> {arr.capacity}" if arr.capacity != old_cap else "no"
        buf = ["_" if x is None else x for x in arr.data]
        rows.append([str(step), str(v), resized, str(copies), str(arr.capacity),
                     str(arr.size), fmt(buf)])
    return headers, rows, total


# ---------------------------------------------------------- linked lists ---

class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def build_list(values):
    head = None
    for v in reversed(values):
        head = ListNode(v, head)
    return head


def list_values(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out


def reverse_list(head):
    prev = None
    cur = head
    while cur:
        nxt = cur.next      # remember the rest of the list
        cur.next = prev     # flip the pointer
        prev = cur          # grow the reversed part
        cur = nxt           # move on
    return prev


def trace_reverse_list(values):
    headers = ["Iteration", "cur", "Reversed part (from prev)", "Remaining (from cur)"]
    prev, cur = None, build_list(values)
    rows = [["start", fmt(cur.val if cur else None), fmt(list_values(prev)), fmt(list_values(cur))]]
    i = 0
    while cur:
        i += 1
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt
        rows.append([str(i), fmt(cur.val if cur else None), fmt(list_values(prev)),
                     fmt(list_values(cur))])
    return headers, rows, list_values(prev)


# ---------------------------------------------------------------- stacks ---

PAIRS = {")": "(", "]": "[", "}": "{"}


def is_balanced(s):
    stack = []
    for ch in s:
        if ch in "([{":
            stack.append(ch)
        elif ch in PAIRS:
            if not stack or stack.pop() != PAIRS[ch]:
                return False
    return not stack


def trace_is_balanced(s):
    headers = ["i", "char", "Action", "Stack (bottom -> top)"]
    rows = []
    stack = []
    for i, ch in enumerate(s):
        if ch in "([{":
            stack.append(ch)
            action = "push"
        elif ch in PAIRS:
            if not stack or stack[-1] != PAIRS[ch]:
                rows.append([str(i), f"`{ch}`", "mismatch -> unbalanced", f"`{''.join(stack)}`"])
                return headers, rows, False
            stack.pop()
            action = f"pop `{PAIRS[ch]}` (matches)"
        else:
            action = "ignore"
        rows.append([str(i), f"`{ch}`", action, f"`{''.join(stack)}`" if stack else "empty"])
    return headers, rows, not stack


# ---------------------------------------------------------------- queues ---

class TwoStackQueue:
    """FIFO queue built from two LIFO stacks; amortized O(1) per operation."""

    def __init__(self):
        self.inbox = []
        self.outbox = []

    def enqueue(self, value):
        self.inbox.append(value)

    def dequeue(self):
        if not self.outbox:
            while self.inbox:
                self.outbox.append(self.inbox.pop())
        if not self.outbox:
            raise IndexError("dequeue from empty queue")
        return self.outbox.pop()


def trace_two_stack_queue(ops):
    q = TwoStackQueue()
    headers = ["Operation", "Returns", "Moved inbox -> outbox?", "inbox (top at right)", "outbox (top at right)"]
    rows = []
    results = []
    for op in ops:
        if op[0] == "enqueue":
            q.enqueue(op[1])
            rows.append([f"enqueue({op[1]})", "-", "no", fmt(q.inbox), fmt(q.outbox)])
        else:
            moved = "yes" if not q.outbox else "no"
            val = q.dequeue()
            results.append(val)
            rows.append(["dequeue()", str(val), moved, fmt(q.inbox), fmt(q.outbox)])
    return headers, rows, results


# ----------------------------------------------------------- hash tables ---

def string_hash(key):
    """Deterministic polynomial string hash (Python's hash() is randomized)."""
    h = 0
    for ch in key:
        h = (h * 31 + ord(ch)) % (2 ** 32)
    return h


class HashTable:
    """Hash map with separate chaining."""

    def __init__(self, num_buckets=5):
        self.buckets = [[] for _ in range(num_buckets)]
        self.size = 0

    def _bucket(self, key):
        return self.buckets[string_hash(key) % len(self.buckets)]

    def put(self, key, value):
        bucket = self._bucket(key)
        for pair in bucket:
            if pair[0] == key:
                pair[1] = value      # key exists: update
                return "update"
        bucket.append([key, value])  # new key: add to the chain
        self.size += 1
        return "insert"

    def get(self, key):
        for k, v in self._bucket(key):
            if k == key:
                return v
        raise KeyError(key)


def trace_hash_table(ops, num_buckets=5):
    table = HashTable(num_buckets)
    headers = ["Operation", "hash(key)", "Bucket", "Result", "Chain in that bucket"]
    rows = []
    results = []
    for op in ops:
        key = op[1]
        h = string_hash(key)
        idx = h % num_buckets
        if op[0] == "put":
            action = table.put(key, op[2])
            label = f"put({key}, {op[2]})"
            result = action
        else:
            label = f"get({key})"
            try:
                val = table.get(key)
                result = f"found {val}"
                results.append(val)
            except KeyError:
                result = "KeyError"
                results.append(None)
        chain = " -> ".join(f"{k}:{v}" for k, v in table.buckets[idx]) or "empty"
        rows.append([label, str(h), str(idx), result, chain])
    return headers, rows, results, table


# ---------------------------------------------------------- binary trees ---

class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def build_tree(level_order):
    """Build a tree from a level-order list where None marks a missing child."""
    if not level_order or level_order[0] is None:
        return None
    root = TreeNode(level_order[0])
    queue = deque([root])
    i = 1
    while queue and i < len(level_order):
        node = queue.popleft()
        if i < len(level_order) and level_order[i] is not None:
            node.left = TreeNode(level_order[i])
            queue.append(node.left)
        i += 1
        if i < len(level_order) and level_order[i] is not None:
            node.right = TreeNode(level_order[i])
            queue.append(node.right)
        i += 1
    return root


def preorder(node):
    return [node.val] + preorder(node.left) + preorder(node.right) if node else []


def inorder(node):
    return inorder(node.left) + [node.val] + inorder(node.right) if node else []


def postorder(node):
    return postorder(node.left) + postorder(node.right) + [node.val] if node else []


def level_order(root):
    if not root:
        return []
    out, queue = [], deque([root])
    while queue:
        node = queue.popleft()
        out.append(node.val)
        if node.left:
            queue.append(node.left)
        if node.right:
            queue.append(node.right)
    return out


def inorder_iterative(root):
    out, stack, node = [], [], root
    while stack or node:
        while node:              # go as far left as possible
            stack.append(node)
            node = node.left
        node = stack.pop()       # visit
        out.append(node.val)
        node = node.right        # then handle the right subtree
    return out


def trace_inorder_iterative(root):
    headers = ["Step", "Action", "Stack (bottom -> top)", "Output so far"]
    rows = []
    out, stack, node = [], [], root
    step = 0
    while stack or node:
        while node:
            stack.append(node)
            step += 1
            rows.append([str(step), f"push {node.val}, go left", fmt([n.val for n in stack]), fmt(out)])
            node = node.left
        node = stack.pop()
        out.append(node.val)
        step += 1
        nxt = f"go right to {node.right.val}" if node.right else "no right child"
        rows.append([str(step), f"pop and visit {node.val}, {nxt}", fmt([n.val for n in stack]), fmt(out)])
        node = node.right
    return headers, rows, out


# ------------------------------------------------------ binary search tree ---

class BST:
    def __init__(self):
        self.root = None

    def insert(self, val):
        if self.root is None:
            self.root = TreeNode(val)
            return
        node = self.root
        while True:
            if val < node.val:
                if node.left is None:
                    node.left = TreeNode(val)
                    return
                node = node.left
            else:
                if node.right is None:
                    node.right = TreeNode(val)
                    return
                node = node.right

    def contains(self, val):
        node = self.root
        while node:
            if val == node.val:
                return True
            node = node.left if val < node.val else node.right
        return False


def _bst_path(root, val):
    path, node = [], root
    while node:
        path.append(node.val)
        if val == node.val:
            return path, True
        node = node.left if val < node.val else node.right
    return path, False


def trace_bst(inserts, searches):
    bst = BST()
    headers = ["Operation", "Nodes compared (root -> down)", "Result"]
    rows = []
    for v in inserts:
        path, _ = _bst_path(bst.root, v)
        bst.insert(v)
        if not path:
            where = "becomes the root"
        else:
            side = "left" if v < path[-1] else "right"
            where = f"placed as {side} child of {path[-1]}"
        rows.append([f"insert {v}", " -> ".join(map(str, path)) or "(empty tree)", where])
    found = []
    for v in searches:
        path, ok = _bst_path(bst.root, v)
        found.append(ok)
        rows.append([f"search {v}", " -> ".join(map(str, path)),
                     "found" if ok else "not found (fell off the tree)"])
    return headers, rows, bst, found


# ------------------------------------------------------------------ heaps ---

class MinHeap:
    def __init__(self):
        self.a = []

    def push(self, val):
        self.a.append(val)
        return self._sift_up(len(self.a) - 1)

    def pop(self):
        a = self.a
        if not a:
            raise IndexError("pop from empty heap")
        a[0], a[-1] = a[-1], a[0]
        smallest = a.pop()
        swaps = self._sift_down(0) if a else []
        return smallest, swaps

    def _sift_up(self, i):
        swaps = []
        a = self.a
        while i > 0:
            parent = (i - 1) // 2
            if a[i] >= a[parent]:
                break
            a[i], a[parent] = a[parent], a[i]
            swaps.append((a[parent], a[i]))
            i = parent
        return swaps

    def _sift_down(self, i):
        swaps = []
        a = self.a
        n = len(a)
        while True:
            left, right, smallest = 2 * i + 1, 2 * i + 2, i
            if left < n and a[left] < a[smallest]:
                smallest = left
            if right < n and a[right] < a[smallest]:
                smallest = right
            if smallest == i:
                return swaps
            a[i], a[smallest] = a[smallest], a[i]
            swaps.append((a[i], a[smallest]))
            i = smallest


def trace_min_heap(ops):
    heap = MinHeap()
    headers = ["Operation", "Returns", "Swaps (moved up, moved down)", "Array after"]
    rows = []
    popped = []
    for op in ops:
        if op[0] == "push":
            swaps = heap.push(op[1])
            rows.append([f"push({op[1]})", "-", ", ".join(f"{x}<->{y}" for x, y in swaps) or "none",
                         fmt(heap.a)])
        else:
            val, swaps = heap.pop()
            popped.append(val)
            rows.append(["pop()", str(val), ", ".join(f"{x}<->{y}" for x, y in swaps) or "none",
                         fmt(heap.a)])
    return headers, rows, heap, popped


# ------------------------------------------------------------------ tries ---

class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_word = False


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word):
        node, created = self.root, 0
        for ch in word:
            if ch not in node.children:
                node.children[ch] = TrieNode()
                created += 1
            node = node.children[ch]
        node.is_word = True
        return created

    def _walk(self, text):
        node = self.root
        for ch in text:
            node = node.children.get(ch)
            if node is None:
                return None
        return node

    def search(self, word):
        node = self._walk(word)
        return node is not None and node.is_word

    def starts_with(self, prefix):
        return self._walk(prefix) is not None


def trace_trie(words, queries):
    trie = Trie()
    headers = ["Operation", "Path walked", "New nodes", "Result"]
    rows = []
    for w in words:
        created = trie.insert(w)
        rows.append([f"insert {w}", " -> ".join(w), str(created), "end-of-word mark set"])
    answers = []
    for q in queries:
        node, walked = trie.root, []
        for ch in q:
            node = node.children.get(ch)
            if node is None:
                break
            walked.append(ch)
        word, prefix = trie.search(q), trie.starts_with(q)
        answers.append((word, prefix))
        if node is None:
            res = f"stops after '{''.join(walked)}': no child '{q[len(walked)]}'"
        else:
            res = f"search={word}, startsWith={prefix}"
        rows.append([f"look up {q}", " -> ".join(walked) or "(root)", "0", res])
    return headers, rows, trie, answers


# ------------------------------------------------------------- union-find ---

class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n

    def find(self, x):
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:   # path compression
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False                # already connected
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra             # union by size: attach smaller under larger
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        return True


def trace_union_find(n, unions):
    uf = UnionFind(n)
    headers = ["Operation", "find(a)", "find(b)", "Action", "parent array"]
    rows = [["start", "-", "-", "every node is its own root", fmt(uf.parent)]]
    merged = []
    for a, b in unions:
        ra, rb = uf.find(a), uf.find(b)
        ok = uf.union(a, b)
        merged.append(ok)
        if ok:
            new_root = uf.find(a)
            child = rb if new_root == ra else ra
            action = f"attach root {child} under root {new_root}"
        else:
            action = "same root: already connected (edge would form a cycle)"
        rows.append([f"union({a}, {b})", str(ra), str(rb), action, fmt(uf.parent)])
    return headers, rows, uf, merged
