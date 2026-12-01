#!/usr/bin/env python3
"""Generate README.md and topics/*.md from the code in dsa/.

Every trace table and every embedded Python listing comes from actually
running (or reading) the code in dsa/, so the pages cannot drift from the
tested implementations.

    python3 tools/build.py          # rewrite README.md and topics/
    python3 tools/build.py --check  # exit 1 if any generated file is stale
"""

import inspect
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from dsa import advanced, graphs, sorting, structures, techniques  # noqa: E402
from dsa.structures import fmt  # noqa: E402

# ------------------------------------------------------------- helpers ---


def table(headers, rows):
    def cell(x):
        return str(x).replace("|", "\\|")

    out = ["| " + " | ".join(cell(h) for h in headers) + " |",
           "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(cell(c) for c in r) + " |")
    return "\n".join(out)


def source(*objs):
    return "\n\n\n".join(inspect.getsource(o).rstrip() for o in objs)


def mermaid(lines):
    return "```mermaid\n" + "\n".join(lines) + "\n```"


def nid(text):
    """Safe Mermaid node id."""
    return "n_" + "".join(c if c.isalnum() else "_" for c in str(text))


def tree_diagram(root, label=lambda n: str(n.val), key=lambda n: n.val):
    lines = ["graph TD"]
    stack = [root]
    while stack:
        node = stack.pop()
        lines.append(f'    {nid(key(node))}["{label(node)}"]')
        for side, child in (("L", node.left), ("R", node.right)):
            if child:
                lines.append(f"    {nid(key(node))} -->|{side}| {nid(key(child))}")
                stack.append(child)
    return lines


def chain_diagram(states, edge_labels, direction="LR"):
    lines = [f"flowchart {direction}"]
    for i, s in enumerate(states):
        lines.append(f'    s{i}["{s}"]')
    for i, lab in enumerate(edge_labels):
        lines.append(f'    s{i} -->|"{lab}"| s{i + 1}')
    return lines


def spaced(values):
    return " ".join(str(v) for v in values)


# --------------------------------------------------------------- topics ---

TOPICS = []


def topic(**kw):
    TOPICS.append(kw)


# 1. Arrays ---------------------------------------------------------------
_vals = [10, 20, 30, 40, 50]
_h, _r, _copies = structures.trace_dynamic_array(_vals)
topic(
    slug="arrays-dynamic-arrays", title="Arrays and Dynamic Arrays", group="Data structures",
    summary="A block of contiguous memory with O(1) access by index. A dynamic array (Python list, Java ArrayList, C++ vector) doubles its capacity when full, so appending stays O(1) on average.",
    explain="""An array stores items side by side in memory, so the address of item `i` is `start + i * item_size`. That is why reading `a[i]` is O(1) no matter how big the array is. The cost is at the edges: inserting or deleting in the middle means shifting everything after that position.

A fixed-size array cannot grow. A **dynamic array** keeps a hidden buffer with spare room (its *capacity*). When the buffer is full, it allocates a buffer twice as large and copies every element across. Copying is O(n), but it happens so rarely that the total cost of n appends is under 3n element writes, which is **amortized O(1)** per append.""",
    diagram=chain_diagram(
        ["capacity 1: 10", "capacity 2: 10 20", "capacity 4: 10 20 30 _", "capacity 4: 10 20 30 40",
         "capacity 8: 10 20 30 40 50 _ _ _"],
        ["append 20: full, copy 1", "append 30: full, copy 2", "append 40: room left", "append 50: full, copy 4"]),
    traces=[(f"Append {fmt(_vals)} to an empty dynamic array that starts with capacity 1.", _h, _r,
             f"5 appends caused {_copies} element copies in total. Doubling keeps total copies below the number of appends times 2.")],
    complexity=[["Read / write `a[i]`", "O(1)", "O(1)"], ["Append (amortized)", "O(1)", "O(1)"],
                ["Append (worst case, during resize)", "O(n)", "O(n)"], ["Insert / delete in the middle", "O(n)", "O(1)"],
                ["Search unsorted", "O(n)", "O(1)"]],
    code=[structures.DynamicArray],
    tips=["Growing by a constant amount (say +10) instead of doubling makes n appends cost O(n^2).",
          "Off-by-one errors live at `len(a) - 1`; write the loop bounds out loud.",
          "In Python, `list.insert(0, x)` and `list.pop(0)` are O(n). Use `collections.deque` for queues."],
)

# 2. Linked list ------------------------------------------------------------
_vals = [1, 2, 3, 4]
_h, _r, _res = structures.trace_reverse_list(_vals)
topic(
    slug="linked-lists", title="Linked Lists (Reversal)", group="Data structures",
    summary="Nodes that each hold a value and a pointer to the next node. Inserting next to a node you already hold is O(1), but finding the i-th node is O(n). Reversal with three pointers is the classic warm-up.",
    explain="""A singly linked list is a chain of nodes, each storing `val` and `next`. There is no index arithmetic, so reaching the i-th node means walking i steps. In exchange, inserting or removing a node after one you already hold is just a pointer change.

To **reverse** a list in place, walk it once with three pointers: `prev` (the head of the part already reversed), `cur` (the node being processed) and `nxt` (saved so we do not lose the rest of the list). Each step flips one arrow.""",
    diagram=["flowchart LR",
             '    subgraph before["Before"]', '    a1["1"] --> a2["2"] --> a3["3"] --> a4["4"] --> a5["None"]', "    end",
             '    subgraph after["After reverse"]', '    b4["4"] --> b3["3"] --> b2["2"] --> b1["1"] --> b5["None"]', "    end"],
    traces=[(f"Reverse the list {' -> '.join(map(str, _vals))}.", _h, _r, f"New head is {_res[0]}; the list reads {fmt(_res)}.")],
    complexity=[["Access i-th node", "O(n)", "O(1)"], ["Insert / delete after a known node", "O(1)", "O(1)"],
                ["Search", "O(n)", "O(1)"], ["Reverse (iterative)", "O(n)", "O(1)"]],
    code=[structures.ListNode, structures.reverse_list],
    tips=["Save `cur.next` before overwriting it, or the rest of the list is lost.",
          "A dummy head node removes special cases when the head itself may change.",
          "Fast and slow pointers find the middle or detect a cycle in one pass."],
)

# 3. Stack ------------------------------------------------------------------
_s = "{[()()]}"
_h, _r, _ok = structures.trace_is_balanced(_s)
topic(
    slug="stacks", title="Stacks (Balanced Brackets)", group="Data structures",
    summary="Last in, first out. Push and pop at the top in O(1). Stacks power undo, function calls, expression parsing and bracket matching.",
    explain="""A stack only lets you touch the most recent item. That makes it perfect for anything nested: the innermost open bracket must be closed first, the most recent function call returns first.

**Balanced brackets:** scan left to right. Push every opening bracket. On a closing bracket, the top of the stack must be its matching opener; pop it. The string is balanced if no mismatch happens and the stack ends empty.""",
    diagram=["flowchart TD",
             '    R["Read next char"] --> O{"Opening bracket?"}',
             '    O -->|yes| P["Push it"] --> R',
             '    O -->|no| C{"Top of stack is its opener?"}',
             '    C -->|yes| Q["Pop"] --> R',
             '    C -->|no| F["Unbalanced"]',
             '    R -->|no chars left| E{"Stack empty?"}',
             '    E -->|yes| T["Balanced"]',
             '    E -->|no| F'],
    traces=[(f"Check `{_s}`.", _h, _r, f"Stack is empty at the end, so the string is {'balanced' if _ok else 'unbalanced'}.")],
    complexity=[["Push / pop / peek", "O(1)", "O(1)"], ["Bracket check of length n", "O(n)", "O(n)"]],
    code=[structures.is_balanced],
    tips=["Check for an empty stack before popping; `)` on its own must fail, not crash.",
          "Forgetting the final `not stack` check accepts strings like `((`.",
          "A monotonic stack (kept increasing or decreasing) solves next-greater-element problems in O(n)."],
)

# 4. Queue --------------------------------------------------------------------
_ops = [("enqueue", 1), ("enqueue", 2), ("enqueue", 3), ("dequeue",), ("enqueue", 4), ("dequeue",), ("dequeue",), ("dequeue",)]
_h, _r, _res = structures.trace_two_stack_queue(_ops)
topic(
    slug="queues", title="Queues (Two-Stack Queue)", group="Data structures",
    summary="First in, first out. Enqueue at the back, dequeue at the front. In Python use `collections.deque`; the classic interview twist builds a queue from two stacks.",
    explain="""A queue serves items in arrival order, which is exactly what breadth-first search, task schedulers and buffers need.

**Queue from two stacks:** push new items onto `inbox`. To dequeue, pop from `outbox`; if `outbox` is empty, first pour every item from `inbox` into `outbox`, which reverses their order so the oldest item ends up on top. Each item is moved at most once, so every operation is amortized O(1).""",
    diagram=["flowchart LR",
             '    E["enqueue x"] --> I["inbox stack"]',
             '    I -->|"only when outbox is empty: pop all and push"| O["outbox stack"]',
             '    O --> D["dequeue returns the top of outbox"]'],
    traces=[("Run enqueue 1, 2, 3, dequeue, enqueue 4, then three dequeues.", _h, _r, f"Values come out as {fmt(_res)}, the same order they went in.")],
    complexity=[["Enqueue", "O(1)", "O(1)"], ["Dequeue (amortized)", "O(1)", "O(1)"], ["Dequeue (worst single call)", "O(n)", "O(1)"],
                ["deque append / popleft", "O(1)", "O(1)"]],
    code=[structures.TwoStackQueue],
    tips=["`list.pop(0)` is O(n); a real queue in Python is `collections.deque`.",
          "Only pour inbox into outbox when outbox is empty, or the order breaks.",
          "A circular buffer gives a fixed-capacity queue with O(1) operations and no allocation."],
)

# 5. Hash table --------------------------------------------------------------
_ops = [("put", "cat", 1), ("put", "dog", 2), ("put", "bird", 3), ("put", "fish", 4), ("put", "cow", 5),
        ("put", "dog", 9), ("get", "bird"), ("get", "rat")]
_h, _r, _res, _table = structures.trace_hash_table(_ops)
_diag = ["flowchart LR"]
for i, bucket in enumerate(_table.buckets):
    _diag.append(f'    b{i}["bucket {i}"]')
    prev = f"b{i}"
    if not bucket:
        _diag.append(f'    b{i} --> e{i}["empty"]')
    for k, v in bucket:
        _diag.append(f'    {prev} --> k_{k}["{k}: {v}"]')
        prev = f"k_{k}"
topic(
    slug="hash-tables", title="Hash Tables (Separate Chaining)", group="Data structures",
    summary="Turn a key into a bucket index with a hash function, then store the pair there. Average O(1) insert, lookup and delete; collisions are handled with chains or probing.",
    explain="""A hash table computes `hash(key) % number_of_buckets` to decide where a key lives. Two different keys can land in the same bucket (a **collision**). With **separate chaining**, each bucket holds a small list of `(key, value)` pairs and we scan that list.

This example uses a simple deterministic string hash `h = h * 31 + ord(ch)` so the numbers are reproducible (Python's built-in `hash()` for strings changes between runs). Real tables also **resize** when the load factor (items / buckets) passes a threshold, which keeps chains short.""",
    diagram=_diag,
    traces=[("5 buckets. Put cat, dog, bird, fish, cow; update dog; then get bird and rat.", _h, _r,
             "cat and bird collide in bucket 2, dog and cow collide in bucket 4. `rat` hashes to bucket 2, the chain is scanned and the key is not found.")],
    complexity=[["Insert / lookup / delete (average)", "O(1)", "O(n) total"], ["Insert / lookup / delete (worst, all collide)", "O(n)", "O(n) total"],
                ["Resize (rehash everything)", "O(n)", "O(n)"]],
    code=[structures.string_hash, structures.HashTable],
    tips=["Keys must be immutable (or at least not change while stored) or they get lost in the wrong bucket.",
          "Iteration order of a hash set is not sorted; sort explicitly if order matters.",
          "Most 'find a pair / count things / seen before' problems become O(n) with a dict or set."],
)

# 6. Tree traversals --------------------------------------------------------
_lvl = [1, 2, 3, 4, 5, None, 6]
_root = structures.build_tree(_lvl)
_h, _r, _res = structures.trace_inorder_iterative(_root)
_summary_rows = [["Preorder (node, left, right)", fmt(structures.preorder(_root))],
                 ["Inorder (left, node, right)", fmt(structures.inorder(_root))],
                 ["Postorder (left, right, node)", fmt(structures.postorder(_root))],
                 ["Level order (BFS)", fmt(structures.level_order(_root))]]
topic(
    slug="binary-tree-traversals", title="Binary Trees and Traversals", group="Trees",
    summary="Each node has up to two children. The four traversals (preorder, inorder, postorder, level order) are the building blocks of almost every tree problem.",
    explain="""A binary tree is either empty or a node with a left subtree and a right subtree. Depth-first traversals differ only in *when* the node itself is visited relative to its subtrees:

- **Preorder**: node, then left, then right. Good for copying or serializing a tree.
- **Inorder**: left, node, right. On a binary search tree this yields sorted order.
- **Postorder**: left, right, node. Good when children must be processed first (deleting, computing heights).
- **Level order**: breadth-first with a queue, one level at a time.

The trace below shows **iterative inorder** with an explicit stack, which is what recursion does behind the scenes.""",
    diagram=tree_diagram(_root),
    traces=[(f"Tree built from level-order list {fmt(_lvl)}. Iterative inorder traversal.", _h, _r, f"Inorder result: {fmt(_res)}."),
            ("All four traversals of the same tree.", ["Traversal", "Order"], _summary_rows, None)],
    complexity=[["Any traversal", "O(n)", "O(h) stack, O(w) queue for BFS"], ["Height h of a balanced tree", "-", "O(log n)"],
                ["Height h of a degenerate (list-like) tree", "-", "O(n)"]],
    code=[structures.TreeNode, structures.preorder, structures.inorder, structures.postorder, structures.level_order,
          structures.inorder_iterative],
    tips=["Recursion depth equals tree height; a skewed tree with 10^5 nodes overflows Python's default limit, so go iterative.",
          "Most tree problems are 'what does each node need from its children?'. Answer that, and postorder writes itself.",
          "For level-by-level output, record `len(queue)` at the start of each level."],
)

# 7. BST ------------------------------------------------------------------------
_ins = [8, 3, 10, 1, 6, 14, 4, 7, 13]
_h, _r, _bst, _found = structures.trace_bst(_ins, [7, 5])
topic(
    slug="binary-search-trees", title="Binary Search Trees", group="Trees",
    summary="A binary tree where every left descendant is smaller and every right descendant is larger (or equal). Search, insert and delete follow one root-to-leaf path: O(log n) if balanced, O(n) if not.",
    explain="""The BST rule lets each comparison discard a whole subtree, just like binary search on a sorted array. To **search**, start at the root and go left when the target is smaller, right when larger. To **insert**, search for the value and attach a new node where the search falls off the tree.

The shape depends on insertion order. Inserting sorted data produces a linked list with O(n) operations, which is why production systems use self-balancing trees (red-black, AVL, B-trees).""",
    diagram=tree_diagram(_bst.root),
    traces=[(f"Insert {fmt(_ins)}, then search for 7 and 5.", _h, _r, f"Inorder traversal gives sorted order: {fmt(structures.inorder(_bst.root))}.")],
    complexity=[["Search / insert / delete (balanced)", "O(log n)", "O(1) iterative"], ["Search / insert / delete (degenerate)", "O(n)", "O(1) iterative"],
                ["Inorder traversal (sorted output)", "O(n)", "O(h)"]],
    code=[structures.BST],
    tips=["Validating a BST needs min/max bounds passed down, not just a parent-child check.",
          "Deleting a node with two children: replace it with its inorder successor (smallest in the right subtree).",
          "Python has no built-in balanced BST; `bisect` on a sorted list or a heap often does the job in interviews."],
)

# 8. Heap -------------------------------------------------------------------------
_ops = [("push", 5), ("push", 3), ("push", 8), ("push", 1), ("push", 9), ("push", 2), ("pop",), ("pop",)]
_h, _r, _heap, _popped = structures.trace_min_heap(_ops)


class _Idx:
    def __init__(self, i, arr):
        self.i, self.val = i, arr[i]
        self.left = _Idx(2 * i + 1, arr) if 2 * i + 1 < len(arr) else None
        self.right = _Idx(2 * i + 2, arr) if 2 * i + 2 < len(arr) else None


topic(
    slug="heaps-priority-queues", title="Heaps and Priority Queues", group="Trees",
    summary="A complete binary tree stored in an array where every parent is smaller than its children (min-heap). The minimum is always at index 0; push and pop are O(log n).",
    explain="""A heap is stored level by level in a plain array: the children of index `i` are `2i + 1` and `2i + 2`, and the parent is `(i - 1) // 2`. No pointers needed.

- **push**: append at the end, then *sift up*, swapping with the parent while smaller.
- **pop**: swap the root with the last item, remove it, then *sift down* the new root, swapping with the smaller child while bigger.

Python's `heapq` module implements a min-heap on a list; negate values for a max-heap.""",
    diagram=tree_diagram(_Idx(0, _heap.a), label=lambda n: f"index {n.i}: {n.val}", key=lambda n: n.i),
    traces=[("Push 5, 3, 8, 1, 9, 2 into an empty min-heap, then pop twice.", _h, _r,
             f"Pops returned {fmt(_popped)}: always the current minimum. The diagram shows the final array {fmt(_heap.a)} as a tree.")],
    complexity=[["Peek min", "O(1)", "O(1)"], ["Push / pop", "O(log n)", "O(1)"], ["Build heap from n items (heapify)", "O(n)", "O(1)"],
                ["Top k of n items with a size-k heap", "O(n log k)", "O(k)"]],
    code=[structures.MinHeap],
    tips=["A heap is not sorted; only the root is guaranteed to be the minimum.",
          "For 'k largest', keep a min-heap of size k and pop whenever it grows past k.",
          "Push tuples like `(priority, counter, item)` so ties never compare the items themselves."],
)

# 9. Trie -----------------------------------------------------------------------------
_words = ["car", "cat", "cart", "dog"]
_qs = ["car", "ca", "cow"]
_h, _r, _trie, _ans = structures.trace_trie(_words, _qs)
_diag = ["graph TD", '    root["root"]']
_stack = [("root", "", _trie.root)]
while _stack:
    _pid, _path, _node = _stack.pop()
    for _ch in sorted(_node.children, reverse=True):
        _child = _node.children[_ch]
        _cid = "t_" + _path + _ch
        _lab = f"{_ch} - end of {_path + _ch}" if _child.is_word else _ch
        _diag.append(f'    {_cid}["{_lab}"]')
        _diag.append(f"    {_pid} --> {_cid}")
        _stack.append((_cid, _path + _ch, _child))
topic(
    slug="tries", title="Tries (Prefix Trees)", group="Trees",
    summary="A tree of characters where each path from the root spells a prefix. Lookups cost O(length of the word), independent of how many words are stored. Used for autocomplete and word games.",
    explain="""Each trie node maps a character to a child node and has a flag saying whether a word ends there. Words that share a prefix share the path: `car`, `cat` and `cart` all reuse the `c -> a` nodes.

- **insert**: walk the characters, creating missing children, then set the end-of-word flag.
- **search(word)**: walk the characters; succeed only if the path exists *and* the flag is set.
- **startsWith(prefix)**: succeed if the path exists at all.""",
    diagram=_diag,
    traces=[(f"Insert {', '.join(_words)}; then look up car, ca and cow.", _h, _r,
             "`ca` is a prefix but not a stored word, so search is False while startsWith is True.")],
    complexity=[["Insert / search / startsWith (word length L)", "O(L)", "O(L) new nodes for insert"],
                ["Total space for all words", "-", "O(total characters)"]],
    code=[structures.TrieNode, structures.Trie],
    tips=["Forgetting the end-of-word flag makes every prefix look like a stored word.",
          "A dict of children is simplest; a fixed array of 26 is faster for lowercase-only input.",
          "Word search on a grid: put the dictionary in a trie and prune DFS paths that leave the trie."],
)

# 10-11. BFS / DFS ------------------------------------------------------------------
GRAPH = {"A": ["B", "C"], "B": ["A", "D", "E"], "C": ["A", "F"], "D": ["B"], "E": ["B", "F"], "F": ["C", "E"]}
_edges = sorted({tuple(sorted((u, v))) for u in GRAPH for v in GRAPH[u]})
_undirected = ["graph LR"] + [f"    {u} --- {v}" for u, v in _edges]
_adj_txt = "; ".join(f"{k}: {', '.join(v)}" for k, v in GRAPH.items())
_h, _r, _order, _dist = graphs.trace_bfs(GRAPH, "A")
topic(
    slug="graph-bfs", title="Graphs: Breadth-First Search (BFS)", group="Graphs",
    summary="Explore a graph in rings: first all neighbors, then their neighbors, using a queue. BFS finds the shortest path (fewest edges) in an unweighted graph.",
    explain="""Store the graph as an **adjacency list**: each node maps to the list of its neighbors. BFS starts from a source, puts it in a queue, and repeatedly takes the oldest node and enqueues every neighbor not seen yet.

Mark a node as seen **when you enqueue it**, not when you dequeue it, or the same node can enter the queue many times. Because nodes are dequeued in order of distance, the first time BFS reaches a node is along a shortest path.""",
    diagram=_undirected,
    traces=[(f"Undirected graph with adjacency list {_adj_txt}. BFS from A, neighbors in list order.", _h, _r,
             "Distances from A: " + ", ".join(f"{k}={v}" for k, v in _dist.items()) + ".")],
    complexity=[["BFS over V nodes and E edges", "O(V + E)", "O(V)"], ["Grid of R x C cells", "O(R * C)", "O(R * C)"]],
    code=[graphs.bfs],
    tips=["Use `collections.deque`; `list.pop(0)` turns BFS into O(V^2).",
          "Multi-source BFS: put every source in the queue at distance 0 (rotting oranges, nearest exit).",
          "For grids, the four neighbors are `(r+1,c) (r-1,c) (r,c+1) (r,c-1)`; check bounds before indexing."],
)
_h, _r, _order = graphs.trace_dfs(GRAPH, "A")
topic(
    slug="graph-dfs", title="Graphs: Depth-First Search (DFS)", group="Graphs",
    summary="Go as deep as possible along one path before backing up. DFS is the tool for connected components, cycle detection, path existence and exhaustive search.",
    explain="""DFS visits a node, then recursively visits each unvisited neighbor before returning. The call stack holds the current path from the start node, so DFS naturally answers questions about paths and reachability.

The trace records each time we **enter** a node (first visit) and **leave** it (all neighbors done). Enter and leave times are the basis of cycle detection in directed graphs and of DFS-based topological sorting.""",
    diagram=_undirected,
    traces=[(f"Same graph ({_adj_txt}). Recursive DFS from A, neighbors in list order.", _h, _r, f"Visit order: {fmt(_order)}.")],
    complexity=[["DFS over V nodes and E edges", "O(V + E)", "O(V) for visited set and stack"]],
    code=[graphs.dfs],
    tips=["Deep graphs can exceed Python's recursion limit (about 1000); switch to an explicit stack.",
          "Counting islands or components: start a DFS from every unvisited node and count the starts.",
          "Directed cycle detection needs three states (unvisited, on current path, done), not just a visited set."],
)

# 12. Dijkstra --------------------------------------------------------------------------
WGRAPH = {"A": [("B", 4), ("C", 1)], "B": [("D", 1)], "C": [("B", 2), ("D", 5)], "D": [("E", 3)], "E": []}
_h, _r, _dist = graphs.trace_dijkstra(WGRAPH, "A", list(WGRAPH))
topic(
    slug="dijkstra-shortest-path", title="Dijkstra's Shortest Path", group="Graphs",
    summary="Shortest paths from one source in a graph with non-negative edge weights. Always expand the closest unfinished node, using a min-heap.",
    explain="""Keep a best-known distance for every node (start: 0, others: infinity) and a min-heap of `(distance, node)` pairs. Repeatedly pop the smallest. **Relax** each outgoing edge: if going through this node gives a shorter distance to a neighbor, record it and push the new pair.

The heap may hold outdated (stale) entries for a node whose distance has since improved. Instead of deleting them, skip any popped entry whose distance is larger than the best known one. Negative edge weights break the algorithm; use Bellman-Ford for those.""",
    diagram=["graph LR"] + [f"    {u} -->|{w}| {v}" for u in WGRAPH for v, w in WGRAPH[u]],
    traces=[("Directed graph shown above. Shortest distances from A.", _h, _r,
             "Final distances: " + ", ".join(f"{k}={v}" for k, v in _dist.items()) +
             ". Note step 4: the old entry (4, B) is stale because B was improved to 3 via C.")],
    complexity=[["Dijkstra with a binary heap", "O((V + E) log V)", "O(V + E)"], ["BFS when all weights are 1", "O(V + E)", "O(V)"]],
    code=[graphs.dijkstra],
    tips=["Skipping stale heap entries is essential; without it the algorithm still works but does extra work.",
          "To recover the path, store `parent[nb] = node` whenever you relax an edge.",
          "Weights of only 0 and 1? A deque-based 0-1 BFS is simpler and faster."],
)

# 13. Topological sort ----------------------------------------------------------------------
DAG = {"A": ["B", "C"], "B": ["D", "E"], "C": ["D"], "D": ["F"], "E": ["F"], "F": []}
_h, _r, _order = graphs.trace_topological_sort(DAG)
topic(
    slug="topological-sort", title="Topological Sort (Kahn's Algorithm)", group="Graphs",
    summary="Order the nodes of a directed acyclic graph so every edge points forward. Used for build systems, course prerequisites and task scheduling.",
    explain="""An edge `X -> Y` means X must come before Y. **Kahn's algorithm** counts each node's incoming edges (its *indegree*). Nodes with indegree 0 have no prerequisites, so they go in a queue. Take one, append it to the order, and decrement the indegree of everything it points to; any node that reaches 0 joins the queue.

If the order ends up shorter than the number of nodes, some nodes never reached indegree 0: the graph has a cycle and no valid order exists.""",
    diagram=["graph LR"] + [f"    {u} --> {v}" for u in DAG for v in DAG[u]],
    traces=[("Read `A --> B` as 'A must happen before B'. Queue processed in FIFO order.", _h, _r, f"One valid order: {fmt(_order)}. Other orders can also be valid.")],
    complexity=[["Kahn's algorithm", "O(V + E)", "O(V)"], ["DFS-based (reverse postorder)", "O(V + E)", "O(V)"]],
    code=[graphs.topological_sort],
    tips=["Always check `len(order) == number_of_nodes` to detect cycles (course schedule problems).",
          "Nodes with no edges at all still need to appear in the indegree map.",
          "Use a min-heap instead of a queue to get the lexicographically smallest order."],
)

# 14. Union-find ---------------------------------------------------------------------------
_unions = [(0, 1), (2, 3), (1, 3), (4, 5), (0, 3)]
_h, _r, _uf, _merged = structures.trace_union_find(6, _unions)
_diag = ["graph BT"]
for _i, _p in enumerate(_uf.parent):
    _diag.append(f'    u{_i}["{_i}"]')
for _i, _p in enumerate(_uf.parent):
    if _i != _p:
        _diag.append(f"    u{_i} --> u{_p}")
topic(
    slug="union-find", title="Union-Find (Disjoint Set Union)", group="Graphs",
    summary="Track which items belong to the same group while groups merge. With path compression and union by size, each operation is nearly O(1).",
    explain="""Every item points to a parent; a root points to itself and names its group. `find(x)` follows parents up to the root. `union(a, b)` finds both roots and, if different, attaches the smaller tree under the larger one (**union by size**). During `find`, every node on the path is re-pointed straight at the root (**path compression**), so later finds are fast.

If `union(a, b)` finds the same root for both, the edge `a - b` would close a cycle. That is how Kruskal's minimum spanning tree and 'redundant connection' problems use it.""",
    diagram=_diag,
    traces=[(f"6 items (0 to 5). Unions in order: {', '.join(str(u) for u in _unions)}.", _h, _r,
             f"Final groups: {{0, 1, 2, 3}} and {{4, 5}}. The last union returned False because 0 and 3 were already connected; its `find(3)` also compressed the path, so 3 now points straight at 0. The diagram shows child --> parent links.")],
    complexity=[["find / union with both optimizations", "O(alpha(n)), effectively constant", "O(n)"],
                ["find without optimizations (worst)", "O(n)", "O(n)"]],
    code=[structures.UnionFind],
    tips=["Always union the *roots*, never the original nodes.",
          "Count components by starting at n and decrementing on every successful union.",
          "Map arbitrary keys (strings, coordinates) to integer ids first, or use a dict for `parent`."],
)

# 15-19. Sorting --------------------------------------------------------------------------
SORT_INPUT = [5, 2, 9, 1, 6, 3]

_h, _r, _res = sorting.trace_bubble_sort(SORT_INPUT)
topic(
    slug="bubble-sort", title="Bubble Sort", group="Sorting",
    summary="Repeatedly swap adjacent items that are out of order. Each pass bubbles the largest remaining item to the end. O(n^2), mainly a teaching tool.",
    explain="""Walk the array comparing neighbors and swap any pair in the wrong order. After pass 1 the maximum is in the last slot; after pass k the last k slots are final. If a pass makes no swaps, the array is sorted and we stop early, which makes bubble sort O(n) on already-sorted input.""",
    diagram=chain_diagram([spaced(r[2].strip("[]").split(", ")) for r in _r], [f"pass {r[0]}" for r in _r[1:]]),
    traces=[(f"Sort {fmt(SORT_INPUT)}.", _h, _r, f"Sorted: {fmt(_res)}.")],
    complexity=[["Worst / average", "O(n^2)", "O(1)"], ["Best (already sorted, early exit)", "O(n)", "O(1)"], ["Stable?", "yes", "-"]],
    code=[sorting.bubble_sort],
    tips=["Without the `swapped` flag the best case is still O(n^2).",
          "Each pass can stop one position earlier because the tail is already final."],
)

_h, _r, _res = sorting.trace_insertion_sort(SORT_INPUT)
topic(
    slug="insertion-sort", title="Insertion Sort", group="Sorting",
    summary="Grow a sorted prefix one item at a time, shifting bigger items right to make room. O(n^2) worst case but very fast on small or nearly sorted arrays.",
    explain="""Think of sorting playing cards in your hand. Take the next card (`key`), slide every bigger card in the sorted part one slot to the right, and drop the key into the gap. Real-world sorts such as Timsort (Python's `sorted`) use insertion sort for short runs because it has tiny overhead.""",
    diagram=chain_diagram([spaced(r[4].strip("[]").split(", ")) for r in _r], [f"insert {r[1]}" for r in _r[1:]]),
    traces=[(f"Sort {fmt(SORT_INPUT)}.", _h, _r, f"Sorted: {fmt(_res)}.")],
    complexity=[["Worst / average", "O(n^2)", "O(1)"], ["Best (already sorted)", "O(n)", "O(1)"], ["Stable?", "yes", "-"]],
    code=[sorting.insertion_sort],
    tips=["Use `>` (not `>=`) when shifting so equal items keep their order (stability).",
          "Running time is O(n + number of inversions), so nearly sorted data is fast."],
)

_h, _r, _res = sorting.trace_merge_sort(SORT_INPUT)


def _merge_tree(a, path="m"):
    label = spaced(a)
    lines = [f'    {path}["{label}"]']
    if len(a) > 1:
        mid = len(a) // 2
        for suffix, part in (("l", a[:mid]), ("r", a[mid:])):
            lines += _merge_tree(part, path + suffix)
            lines.append(f"    {path} --> {path + suffix}")
    return lines


topic(
    slug="merge-sort", title="Merge Sort", group="Sorting",
    summary="Split the array in half, sort each half recursively, then merge the two sorted halves. Always O(n log n) and stable, at the cost of O(n) extra memory.",
    explain="""Merge sort is the textbook **divide and conquer** algorithm. Splitting stops at arrays of length 1, which are trivially sorted. The real work is `merge`: two pointers walk the sorted halves and repeatedly copy the smaller front item. There are about log n levels of splitting and each level does O(n) merging work.

The diagram shows the split tree; the trace shows every merge in the order the recursion performs them.""",
    diagram=["graph TD"] + _merge_tree(SORT_INPUT),
    traces=[(f"Sort {fmt(SORT_INPUT)}.", _h, _r, f"Sorted: {fmt(_res)}.")],
    complexity=[["All cases", "O(n log n)", "O(n)"], ["Stable?", "yes (take from the left half on ties)", "-"]],
    code=[sorting.merge_sort, sorting.merge],
    tips=["Use `<=` in merge to keep it stable.",
          "Merge sort is the natural choice for linked lists (no random access needed) and external sorting of huge files.",
          "Counting inversions is merge sort plus one counter in the merge step."],
)

_h, _r, _res = sorting.trace_quick_sort(SORT_INPUT)
_qdiag = ["graph TD"]
for _row in _r:
    _qdiag.append(f'    q{_row[0]}["range {_row[1]}: {spaced(_row[2].strip("[]").split(", "))}, pivot {_row[3]} lands at {_row[4]}"]')
_ranges = [tuple(map(int, _row[1].split(".."))) for _row in _r]
for _k in range(1, len(_r)):
    _lo, _hi = _ranges[_k]
    _par = max(p for p in range(_k) if _ranges[p][0] <= _lo and _hi <= _ranges[p][1])
    _side = "left part" if _hi < int(_r[_par][4]) else "right part"
    _qdiag.append(f"    q{_par + 1} -->|{_side}| q{_k + 1}")
topic(
    slug="quick-sort", title="Quick Sort", group="Sorting",
    summary="Pick a pivot, partition the array into smaller and larger items, then sort both sides. O(n log n) on average, in place, and usually the fastest comparison sort in practice.",
    explain="""**Lomuto partition** (used here) takes the last item as the pivot. Index `i` marks the end of the 'smaller than pivot' zone. Scan with `j`; whenever `a[j] < pivot`, swap it into the zone and grow the zone. Finally swap the pivot into position `i`: everything left of it is smaller, everything right is greater or equal, and the pivot is in its final sorted spot.

A bad pivot (for example, always the largest item, as on already-sorted input with last-element pivots) gives O(n^2). Random pivots make that very unlikely.""",
    diagram=_qdiag,
    traces=[(f"Sort {fmt(SORT_INPUT)} with last-element pivots. Each row is one partition call, in the order they run.", _h, _r, f"Sorted: {fmt(_res)}.")],
    complexity=[["Average", "O(n log n)", "O(log n) recursion"], ["Worst (bad pivots)", "O(n^2)", "O(n) recursion"], ["Stable?", "no", "-"]],
    code=[sorting.quick_sort],
    tips=["Pick a random pivot (swap it to the end first) to avoid the sorted-input worst case.",
          "Many equal keys? Three-way partitioning (Dutch national flag) avoids O(n^2).",
          "Quickselect uses the same partition to find the k-th smallest item in O(n) average."],
)

_h, _r, _res = sorting.trace_heap_sort(SORT_INPUT)
topic(
    slug="heap-sort", title="Heap Sort", group="Sorting",
    summary="Build a max-heap in place, then repeatedly swap the max to the end and shrink the heap. O(n log n) in all cases with O(1) extra memory, but not stable.",
    explain="""Phase 1 **builds a max-heap** by sifting down every non-leaf node from the last one up to the root; this takes O(n). Phase 2 repeats: swap the root (the maximum) with the last item of the heap, shrink the heap by one, and sift the new root down. The sorted part grows from the right.""",
    diagram=chain_diagram(
        [f"{r[0]}: heap {spaced(r[2].strip('[]').split(', '))} / sorted {spaced(r[3].strip('[]').split(', ')) or 'none'}" for r in _r],
        [r[1].split(",")[0] for r in _r[1:]], direction="TD"),
    traces=[(f"Sort {fmt(SORT_INPUT)}.", _h, _r, f"Sorted: {fmt(_res)}.")],
    complexity=[["All cases", "O(n log n)", "O(1)"], ["Build heap phase", "O(n)", "O(1)"], ["Stable?", "no", "-"]],
    code=[sorting.heap_sort, sorting._sift_down_max],
    tips=["Children of `i` are `2i + 1` and `2i + 2`; the last non-leaf is `n // 2 - 1`.",
          "Sift down only within the current heap size, not the whole array."],
)

# 20. Binary search --------------------------------------------------------------------
BS = [1, 3, 5, 7, 9, 11, 13, 15, 17]
_h, _r, _res = techniques.trace_binary_search(BS, 15)
_h2, _r2, _res2 = techniques.trace_binary_search(BS, 4)
topic(
    slug="binary-search", title="Binary Search", group="Techniques",
    summary="Halve a sorted search range each step by comparing with the middle item. O(log n). The same idea finds the smallest value that satisfies any monotonic condition.",
    explain="""Keep a range `[lo, hi]` that must contain the target if it exists. Look at `mid = (lo + hi) // 2`. If `a[mid]` is too small, the target can only be right of mid; if too big, only left. Each step throws away half the range, so a million items need about 20 steps.

The pattern generalizes: **binary search on the answer** looks for the smallest `x` where `check(x)` becomes true (minimum capacity to ship packages in D days, Koko eating bananas, and so on).""",
    diagram=chain_diagram([f"lo {r[1]} hi {r[2]} mid {r[3]}, value {r[4]}" for r in _r] + [f"found at index {_res}"],
                          ["too small, go right" if "<" in r[5] else "too big, go left" if ">" in r[5] else "equal" for r in _r]),
    traces=[(f"Search for 15 in {fmt(BS)}.", _h, _r, f"Found at index {_res}."),
            ("Search for 4 (not present).", _h2, _r2, "The range becomes empty, so the answer is -1. `lo` = 2 is where 4 would be inserted.")],
    complexity=[["Search in sorted array", "O(log n)", "O(1)"], ["Search on answer over range V with an O(n) check", "O(n log V)", "O(1)"]],
    code=[techniques.binary_search],
    tips=["Loop while `lo <= hi` for exact match; mismatched bounds cause infinite loops or skipped items.",
          "When the search ends without a match, `lo` is the insertion point (what `bisect.bisect_left` returns).",
          "In languages with fixed-width integers use `lo + (hi - lo) // 2` to avoid overflow."],
)

# 21. Two pointers ------------------------------------------------------------------------
TP = [1, 2, 4, 7, 11, 15]
_h, _r, _res = techniques.trace_pair_with_sum(TP, 15)
topic(
    slug="two-pointers", title="Two Pointers", group="Techniques",
    summary="Move two indices through an array, usually from both ends toward the middle, to replace an O(n^2) pair search with one O(n) pass. Works when the input is sorted or has another monotonic property.",
    explain="""For **pair with target sum** in a sorted array, start with `left` at the smallest item and `right` at the largest. If the sum is too small, the only way to increase it is to move `left` right. If too large, move `right` left. Every step rules out one item for good, so the scan is linear.

Other two-pointer shapes: fast/slow pointers (linked list cycles), read/write pointers (remove duplicates in place), and pointers on two different arrays (merging).""",
    diagram=["flowchart TD",
             '    S["sum = a at left + a at right"] --> Q{"Compare sum with target"}',
             '    Q -->|equal| F["Return the pair"]',
             '    Q -->|"too small"| L["left moves right"] --> S',
             '    Q -->|"too big"| R["right moves left"] --> S'],
    traces=[(f"Find two numbers in {fmt(TP)} that add up to 15.", _h, _r, f"Indices {_res}: {TP[_res[0]]} + {TP[_res[1]]} = 15.")],
    complexity=[["Pair sum on sorted array", "O(n)", "O(1)"], ["Same on unsorted array (sort first)", "O(n log n)", "O(1) extra"]],
    code=[techniques.pair_with_sum],
    tips=["Unsorted input with indices required? Use a hash map instead (sorting loses original positions).",
          "3Sum is: sort, fix one item, then run two pointers on the rest, skipping duplicates."],
)

# 22. Sliding window -----------------------------------------------------------------------
SW = "abcabcbb"
_h, _r, _res = techniques.trace_longest_unique_substring(SW)
topic(
    slug="sliding-window", title="Sliding Window", group="Techniques",
    summary="Keep a contiguous window `[left, right]` and slide it across the input, growing on the right and shrinking on the left, to answer 'longest/shortest subarray or substring with property X' in O(n).",
    explain="""For **longest substring without repeating characters**, extend `right` one character at a time. Remember the last index of each character. If the new character already appears *inside* the current window, jump `left` to just past that earlier copy. The window is then repeat-free again, and its length is a candidate answer.

Both pointers only move forward, so the total work is O(n) even though the window changes size.""",
    diagram=["flowchart TD",
             '    A["Move right one step, read char"] --> B{"char seen inside window?"}',
             '    B -->|yes| C["left jumps past its previous index"] --> D',
             '    B -->|no| D["Record index of char"]',
             '    D --> E["best = max of best and window length"] --> A'],
    traces=[(f"Longest substring without repeats in `{SW}`.", _h, _r, f"Answer: {_res} (for example `abc`).")],
    complexity=[["Variable-size window", "O(n)", "O(size of alphabet)"], ["Fixed-size window of k", "O(n)", "O(1) to O(k)"]],
    code=[techniques.longest_unique_substring],
    tips=["Check `last_seen[ch] >= left`; an old copy outside the window must not move `left` backwards.",
          "Fixed-size windows: add the entering item and subtract the leaving one instead of recomputing.",
          "Windows need monotonic behavior; with negative numbers in 'subarray sum = k', use prefix sums instead."],
)

# 23. Recursion -----------------------------------------------------------------------------
_h, _r, _res = techniques.trace_factorial(4)
topic(
    slug="recursion", title="Recursion and the Call Stack", group="Techniques",
    summary="A function that solves a problem by calling itself on a smaller input, plus a base case that stops it. Every call waits on the call stack until its sub-call returns.",
    explain="""Recursion has two parts: the **base case** (an input small enough to answer directly) and the **recursive case** (reduce the problem and combine the sub-answer). Each call gets its own frame on the call stack holding its local variables; frames pile up on the way down and are removed on the way back up.

The trace makes the stack visible for `factorial(4)`: four calls go down, then four returns multiply the results on the way up.""",
    diagram=["graph TD",
             '    f4["factorial 4"] -->|calls| f3["factorial 3"]',
             '    f3 -->|calls| f2["factorial 2"]',
             '    f2 -->|calls| f1["factorial 1: base case"]',
             '    f1 -.->|returns 1| f2',
             '    f2 -.->|returns 2| f3',
             '    f3 -.->|returns 6| f4'],
    traces=[("Evaluate `factorial(4)`.", _h, _r, f"Result: {_res}.")],
    complexity=[["factorial(n)", "O(n)", "O(n) call stack"], ["Naive Fibonacci (two calls each)", "O(2^n)", "O(n)"],
                ["Memoized Fibonacci", "O(n)", "O(n)"]],
    code=[techniques.factorial],
    tips=["Every recursive function needs a base case that is always reached.",
          "Python's default recursion limit is about 1000 frames; convert deep recursion to a loop or explicit stack.",
          "If the same arguments repeat, add memoization (`functools.cache`) and you have top-down dynamic programming."],
)

# 24. Backtracking -------------------------------------------------------------------------
_h, _r, _res = techniques.trace_subsets([1, 2, 3])


def _subset_tree(nums):
    lines = ["graph TD"]

    def go(path, start):
        pid = "p_" + ("_".join(map(str, path)) or "root")
        lines.append(f'    {pid}["{spaced(path) or "empty"}"]')
        for i in range(start, len(nums)):
            child = path + [nums[i]]
            cid = "p_" + "_".join(map(str, child))
            go(child, i + 1)
            lines.append(f"    {pid} -->|add {nums[i]}| {cid}")

    go([], 0)
    return lines


topic(
    slug="backtracking", title="Backtracking (Subsets)", group="Techniques",
    summary="Build a solution one choice at a time; after exploring a choice, undo it and try the next. Generates subsets, permutations and combinations, and solves constraint puzzles like N-Queens and Sudoku.",
    explain="""Backtracking is depth-first search over a tree of decisions. The template is always **choose, explore, un-choose**: append a choice to `path`, recurse, then pop it so `path` is clean for the next option.

For **subsets**, every node of the decision tree is a valid answer, so we record `path` on entry. Passing `i + 1` as the next start index means each number is only considered after the ones before it, which avoids duplicates like `[2, 1]`.""",
    diagram=_subset_tree([1, 2, 3]),
    traces=[("Generate all subsets of [1, 2, 3].", _h, _r, f"{len(_res)} subsets in this order: {', '.join(fmt(s) for s in _res)}.")],
    complexity=[["Subsets of n items", "O(n * 2^n)", "O(n) recursion plus output"], ["Permutations of n items", "O(n * n!)", "O(n) recursion plus output"]],
    code=[techniques.subsets],
    tips=["Append `path.copy()` (or `path[:]`), not `path`, or every recorded answer ends up empty.",
          "Prune early: stop exploring a branch as soon as it cannot lead to a valid answer.",
          "With duplicate inputs, sort first and skip `nums[i] == nums[i - 1]` when `i > start`."],
)

# 25-26. Dynamic programming ----------------------------------------------------------------
COINS, AMOUNT = [1, 3, 4], 6
_h, _r, _res, _used = techniques.trace_coin_change(COINS, AMOUNT)
_cdiag = ["flowchart LR"] + [f'    d{a}["dp {a} = {_r[a][2]}"]' for a in range(AMOUNT + 1)]
for _a in range(1, AMOUNT + 1):
    for _c in COINS:
        if _c <= _a:
            _cdiag.append(f"    d{_a - _c} -->|\"+{_c}\"| d{_a}")
topic(
    slug="dynamic-programming-1d", title="Dynamic Programming 1D (Coin Change)", group="Dynamic programming",
    summary="Solve each subproblem once, store the answer, and build bigger answers from smaller ones. Coin change finds the fewest coins for an amount, where greedy choices fail.",
    explain="""Define `dp[a]` = fewest coins that sum to `a`. The base case is `dp[0] = 0`. For any other amount, the last coin used was some coin `c`, leaving `a - c`, so `dp[a] = min(dp[a - c] + 1)` over all coins `c <= a`. Filling the table from 0 upward guarantees every `dp[a - c]` is ready when needed.

With coins 1, 3, 4 and amount 6, **greedy** (always take the biggest coin) picks 4 + 1 + 1 = 3 coins. DP finds 3 + 3 = 2 coins.""",
    diagram=_cdiag,
    traces=[(f"Coins {fmt(COINS)}, amount {AMOUNT}.", _h, _r, f"Answer: {_res} coins ({' + '.join(map(str, _used))}).")],
    complexity=[["Coin change, n coins, amount A", "O(n * A)", "O(A)"]],
    code=[techniques.coin_change],
    tips=["Initialize unreachable amounts to infinity, not 0, and return -1 if `dp[A]` stays infinite.",
          "Counting the number of ways is a different recurrence: loop over coins on the outside to avoid counting orders twice.",
          "Recipe for any DP: define the state in words, write the recurrence, set base cases, pick a fill order."],
)

X, Y = "ABCBDAB", "BDCABA"
_h, _r, _res, _seq = techniques.lcs_table(X, Y)
topic(
    slug="dynamic-programming-2d", title="Dynamic Programming 2D (Longest Common Subsequence)", group="Dynamic programming",
    summary="A 2D table where cell `(i, j)` answers the problem for the first i characters of one string and the first j of the other. LCS is the base of diff tools and edit-distance style problems.",
    explain="""Let `dp[i][j]` be the length of the longest common subsequence of `x[:i]` and `y[:j]`. Row 0 and column 0 are 0 (an empty string shares nothing).

- If `x[i-1] == y[j-1]`, that character extends the best answer without it: `dp[i][j] = dp[i-1][j-1] + 1`.
- Otherwise drop one character from either string and keep the better result: `dp[i][j] = max(dp[i-1][j], dp[i][j-1])`.

Fill row by row; the answer is in the bottom-right cell. Walking back from that cell along the choices recovers an actual subsequence.""",
    diagram=["flowchart TD",
             '    S["Cell i, j"] --> Q{"x at i-1 equals y at j-1?"}',
             '    Q -->|yes| D["Diagonal cell plus 1"]',
             '    Q -->|no| M["Max of cell above and cell to the left"]'],
    traces=[(f"x = `{X}` (rows), y = `{Y}` (columns). Full DP table.", _h, _r,
             f"LCS length is {_res}; walking back from the bottom-right cell gives `{_seq}`.")],
    complexity=[["LCS of lengths m and n", "O(m * n)", "O(m * n), or O(min(m, n)) for length only"]],
    code=[techniques.lcs],
    tips=["The `+1` in table size is for the empty prefix; it removes all boundary checks.",
          "Only the previous row is needed for the length, so two rows are enough.",
          "Edit distance uses the same grid with insert, delete and replace costs."],
)

# ------------------------------------------------- additional topics ---

# LRU cache --------------------------------------------------------------
_ops = [("put", 1, 1), ("put", 2, 2), ("get", 1), ("put", 3, 3), ("get", 2), ("put", 4, 4), ("get", 1), ("get", 3), ("get", 4)]
_h, _r, _res = advanced.trace_lru(2, _ops)
topic(
    slug="lru-cache", title="LRU Cache (Hash Map + Doubly Linked List)", group="Data structures",
    summary="A fixed-size cache that evicts the least recently used key. A hash map gives O(1) lookup and a doubly linked list keeps keys in usage order, so get and put are both O(1).",
    explain="""An LRU (least recently used) cache needs two things at once: find a key fast, and know which key was touched longest ago. Neither structure alone does both, so combine them:

- a **hash map** from key to list node, for O(1) lookup;
- a **doubly linked list** ordered from least recently used (front) to most recently used (back), for O(1) moves and evictions.

Every `get` or `put` of an existing key unlinks its node and re-attaches it at the back. When a new key arrives and the cache is full, the node at the front is removed from both the list and the map. Two sentinel nodes (`head` and `tail`) remove all empty-list special cases.""",
    diagram=["flowchart LR",
             '    M["hash map: key to node"] -.-> N1',
             '    M -.-> N2',
             '    H["head sentinel"] --> N1["key 3: least recent"]',
             '    N1 --> N2["key 4: most recent"]',
             '    N2 --> T["tail sentinel"]',
             '    T -->|"next put of a new key evicts"| N1'],
    traces=[("Capacity 2. put(1,1), put(2,2), get(1), put(3,3), get(2), put(4,4), get(1), get(3), get(4).", _h, _r,
             f"The gets returned {fmt(_res)}. Key 2 was evicted because get(1) made key 1 more recent; later key 1 was evicted in turn.")],
    complexity=[["get / put", "O(1)", "O(capacity)"]],
    code=[advanced._Node, advanced.LRUCache],
    tips=["Update recency on `get` too, not only on `put`.",
          "When updating an existing key, move it to the back; do not insert a second node.",
          "In Python, `collections.OrderedDict` with `move_to_end` and `popitem(last=False)` is a valid shortcut; interviewers often ask for the linked-list version anyway."],
)

# Fenwick tree -------------------------------------------------------------
FW = [3, 2, -1, 6, 5, 4, -3, 3]
_ft = advanced.FenwickTree.from_list(FW)
_tree_before = list(_ft.tree)
_hq, _rq, _sum7 = advanced.trace_fenwick_query(_ft, 7)
_ha, _ra = advanced.trace_fenwick_add(_ft, 3, 2)
_fdiag = ["graph BT"]
for _i in range(1, len(FW) + 1):
    _low = _i & -_i
    _fdiag.append(f'    f{_i}["tree {_i}: positions {_i - _low + 1} to {_i}, sum {_tree_before[_i]}"]')
for _i in range(1, len(FW) + 1):
    _p = _i + (_i & -_i)
    if _p <= len(FW):
        _fdiag.append(f"    f{_i} --> f{_p}")
topic(
    slug="fenwick-tree", title="Fenwick Tree (Binary Indexed Tree)", group="Trees",
    summary="An array where entry i stores the sum of a block of positions ending at i, sized by i's lowest set bit. Prefix sums and point updates both take O(log n) with a few lines of code.",
    explain="""A Fenwick tree answers 'sum of the first i items' while items keep changing. Plain prefix sums answer queries in O(1) but cost O(n) per update; a Fenwick tree makes both O(log n).

Positions are 1-indexed. `lowbit(i) = i & -i` is the value of i's lowest set bit, and `tree[i]` holds the sum of positions `i - lowbit(i) + 1` through `i`.

- **prefix_sum(i)**: add `tree[i]`, then strip the lowest bit (`i -= lowbit(i)`) until i is 0.
- **add(i, delta)**: add delta to `tree[i]`, then move to the next block that also covers position i (`i += lowbit(i)`).

The diagram shows each node's block and the update path upward.""",
    diagram=_fdiag,
    traces=[(f"Values {fmt(FW)} at positions 1 to 8, so `tree` = {fmt(_tree_before[1:])}. Query prefix_sum(7).", _hq, _rq,
             f"prefix_sum(7) = {_sum7}, which equals {' + '.join(map(str, FW[:7]))}, using only {len(_rq)} lookups."),
            ("Then add(3, +2): position 3 changes from -1 to 1.", _ha, _ra,
             f"Only {len(_ra)} entries changed. tree is now {fmt(_ft.tree[1:])}.")],
    complexity=[["prefix_sum / range_sum", "O(log n)", "O(1)"], ["add (point update)", "O(log n)", "O(1)"],
                ["Build by n adds", "O(n log n)", "O(n)"]],
    code=[advanced.FenwickTree],
    tips=["Fenwick trees are 1-indexed; shifting by one is the classic bug.",
          "`range_sum(l, r) = prefix_sum(r) - prefix_sum(l - 1)`.",
          "Count inversions or 'smaller numbers after self' by adding 1 at each value's rank while scanning."],
)

# Segment tree --------------------------------------------------------------
SEG = [2, 1, 5, 3, 4, 6]
_st = advanced.SegmentTree(SEG)
_h, _r, _total = advanced.trace_segment_query(_st, 1, 4)


def _seg_diagram(st):
    lines = ["graph TD"]

    def go(node, lo, hi):
        lines.append(f'    s{node}["range {lo} to {hi}: sum {st.sums[node]}"]')
        if lo < hi:
            mid = (lo + hi) // 2
            go(2 * node, lo, mid)
            go(2 * node + 1, mid + 1, hi)
            lines.append(f"    s{node} --> s{2 * node}")
            lines.append(f"    s{node} --> s{2 * node + 1}")

    go(1, 0, st.n - 1)
    return lines


topic(
    slug="segment-tree", title="Segment Tree (Range Sum Queries)", group="Trees",
    summary="A binary tree where each node stores an aggregate (sum, min, max) of an index range. Range queries and point updates are O(log n), and the aggregate can be anything associative.",
    explain="""The root covers the whole array, and each node splits its range in half between two children. Leaves are single items. Each node stores the sum of its range.

To **query** `[left, right]`, start at the root. A node whose range is **fully inside** the query contributes its stored sum and stops. A node with **no overlap** contributes 0 and stops. A **partial** overlap asks both children. At most about four nodes per level are visited, so a query is O(log n). An **update** changes one leaf and recomputes the sums on its path back to the root.

Swap `+` for `min` or `max` (and 0 for infinity) to answer range-minimum or range-maximum queries.""",
    diagram=_seg_diagram(_st),
    traces=[(f"Array {fmt(SEG)} (indices 0 to 5). Query the sum of indices 1 to 4.", _h, _r,
             f"Sum = {_total} ({' + '.join(map(str, SEG[1:5]))}). Fully covered nodes were used whole instead of visiting their leaves.")],
    complexity=[["Range query", "O(log n)", "O(log n) recursion"], ["Point update", "O(log n)", "O(log n) recursion"],
                ["Build", "O(n)", "O(n), allocate 4n slots"]],
    code=[advanced.SegmentTree],
    tips=["Allocate `4 * n` slots for the recursive layout; `2 * n` is not always enough.",
          "Use a Fenwick tree when you only need prefix sums with point updates; it is shorter.",
          "Range updates (add x to a whole range) need lazy propagation, a common follow-up."],
)

# Kruskal MST ----------------------------------------------------------------
MST_NAMES = ["A", "B", "C", "D", "E"]
MST_EDGES = [(4, 0, 1), (1, 0, 2), (2, 1, 2), (5, 1, 3), (8, 2, 3), (10, 2, 4), (2, 3, 4), (6, 1, 4)]
_h, _r, _total, _chosen = advanced.trace_kruskal(5, MST_EDGES, MST_NAMES)
_chosen_set = {(u, v) for _, u, v in _chosen}
_kdiag = ["graph LR"]
for _w, _u, _v in MST_EDGES:
    _link = "===" if (_u, _v) in _chosen_set else "---"
    _kdiag.append(f"    {MST_NAMES[_u]} {_link}|{_w}| {MST_NAMES[_v]}")
topic(
    slug="minimum-spanning-tree", title="Minimum Spanning Tree (Kruskal's Algorithm)", group="Graphs",
    summary="Connect every node of a weighted undirected graph with the cheapest possible set of edges and no cycles. Kruskal's algorithm sorts edges by weight and keeps each one that joins two different components, using union-find.",
    explain="""A spanning tree of a connected graph with V nodes uses exactly V - 1 edges and reaches every node. The **minimum** spanning tree has the smallest total weight (network cabling, clustering, approximating harder problems).

**Kruskal's algorithm** is greedy: sort all edges from lightest to heaviest and walk the list. If an edge connects two nodes that are not yet connected, take it and union their components; if they are already connected, the edge would close a cycle, so skip it. Stop after V - 1 edges. The greedy choice is safe because the lightest edge crossing any split of the nodes always belongs to some minimum spanning tree.""",
    diagram=_kdiag,
    traces=[("Undirected graph above (thick links are the result). Edges sorted by weight, ties by endpoints.", _h, _r,
             f"MST weight {_total} using {', '.join(f'{MST_NAMES[u]}-{MST_NAMES[v]}' for _, u, v in _chosen)}.")],
    complexity=[["Kruskal (sort + union-find)", "O(E log E)", "O(V + E)"], ["Prim with a binary heap", "O(E log V)", "O(V + E)"]],
    code=[advanced.kruskal],
    tips=["If the graph is disconnected you get a spanning forest with fewer than V - 1 edges; check the count.",
          "Prim's algorithm grows one tree from a start node with a heap and suits dense graphs.",
          "'Min cost to connect all points' problems are MST problems on a complete graph."],
)

# Prefix sums ----------------------------------------------------------------
PS, PK = [1, 2, 3, -2, 2, 1], 3
_h, _r, _res = advanced.trace_count_subarrays_with_sum(PS, PK)
topic(
    slug="prefix-sums", title="Prefix Sums (Subarray Sum Equals K)", group="Techniques",
    summary="Precompute running totals so the sum of any range is one subtraction. Combined with a hash map, prefix sums count subarrays with a target sum in O(n), even with negative numbers.",
    explain="""Let `prefix[i]` be the sum of the first i items. Then the sum of items `l` through `r` is `prefix[r + 1] - prefix[l]`: one subtraction instead of a loop.

To **count subarrays that sum to k**, walk the array keeping the running prefix and a hash map of how many times each prefix value has appeared. A subarray ending here sums to k exactly when an earlier prefix equals `prefix - k`, so add that count. Start the map with `{0: 1}` so subarrays that begin at index 0 are counted.

Sliding windows cannot do this when numbers can be negative, because growing the window no longer only increases the sum.""",
    diagram=["flowchart LR",
             '    P0["prefix before l"] -->|"items l to r"| P1["prefix after r"]',
             '    P1 --> S["range sum = prefix after r minus prefix before l"]',
             '    S --> K{"equals k?"}',
             '    K -->|"look up prefix minus k in the hash map"| C["add its count"]'],
    traces=[(f"nums = {fmt(PS)}, k = {PK}.", _h, _r,
             f"{_res} subarrays sum to {PK}: " + ", ".join(fmt(PS[i:j]) for i in range(len(PS)) for j in range(i + 1, len(PS) + 1) if sum(PS[i:j]) == PK) + ".")],
    complexity=[["Build prefix array", "O(n)", "O(n)"], ["Range sum query", "O(1)", "O(1)"], ["Count subarrays with sum k", "O(n)", "O(n)"]],
    code=[advanced.count_subarrays_with_sum],
    tips=["Seed the map with `{0: 1}` or you miss subarrays that start at index 0.",
          "Look up `prefix - k` before inserting the current prefix, or k = 0 counts empty subarrays.",
          "2D prefix sums answer rectangle-sum queries in O(1) after O(rows * cols) setup."],
)

# Monotonic stack -------------------------------------------------------------
MS = [2, 1, 2, 4, 3]
_h, _r, _res = advanced.trace_next_greater(MS)
topic(
    slug="monotonic-stack", title="Monotonic Stack (Next Greater Element)", group="Techniques",
    summary="A stack kept in sorted order. Each new item pops every item it beats, and those pops are exactly the answers to 'next greater' or 'next smaller' questions, all in O(n).",
    explain="""Scan left to right and keep a stack of indices whose next greater element is still unknown. Their values are **decreasing** from bottom to top. When a new value `x` arrives, every stacked value smaller than `x` has just found its answer: pop it and record `x`. Then push the new index.

Each index is pushed once and popped at most once, so the whole scan is O(n), even though there is a loop inside a loop. The same idea answers daily temperatures, stock span, largest rectangle in a histogram and trapping rain water.""",
    diagram=["flowchart TD",
             '    A["Read next value x"] --> B{"Stack top value smaller than x?"}',
             '    B -->|yes| C["Pop it: its answer is x"] --> B',
             '    B -->|no| D["Push index of x"] --> A',
             '    A -->|"input done"| E["Indices left on the stack get -1"]'],
    traces=[(f"Next greater element for {fmt(MS)}.", _h, _r, f"Result: {fmt(_res)}.")],
    complexity=[["Next greater / smaller for all items", "O(n)", "O(n)"]],
    code=[advanced.next_greater],
    tips=["Store indices, not values, so you can write answers back and compute distances.",
          "Use `<` vs `<=` deliberately: it decides how equal values are treated.",
          "Circular arrays: loop over `2 * n` indices and use `i % n`."],
)

# KMP --------------------------------------------------------------------------
KT, KP = "abacababcab", "ababc"
_h, _r, _res, _lps = advanced.trace_kmp(KT, KP)
topic(
    slug="kmp-string-matching", title="KMP String Matching", group="Techniques",
    summary="Find a pattern in a text in O(n + m) by never moving backwards in the text. A precomputed prefix table tells the matcher how far to fall back after a mismatch.",
    explain="""The naive search restarts the pattern at the next text position after every mismatch, which can cost O(n * m). **Knuth-Morris-Pratt (KMP)** notices that the characters already matched are known, so it can reuse them.

The **prefix function** `lps[i]` is the length of the longest proper prefix of `pattern[:i + 1]` that is also a suffix of it. During the scan, `j` is how many pattern characters currently match. On a mismatch, set `j = lps[j - 1]` and try again, instead of restarting at 0. The text index `i` only moves forward.""",
    diagram=["flowchart TD",
             '    A["Compare text at i with pattern at j"] --> B{"Equal?"}',
             '    B -->|yes| C["j plus 1, then i plus 1"] --> D{"j equals pattern length?"}',
             '    D -->|yes| M["Report match, j = lps at j minus 1"] --> A',
             '    D -->|no| A',
             '    B -->|"no, j above 0"| F["Fall back: j = lps at j minus 1"] --> A',
             '    B -->|"no, j is 0"| G["i plus 1"] --> A'],
    traces=[(f"Prefix table for pattern `{KP}`.", ["i"] + [str(i) for i in range(len(KP))],
             [["char"] + list(KP), ["lps"] + [str(v) for v in _lps]], None),
            (f"Search `{KP}` in `{KT}`.", _h, _r, f"Matches at {fmt(_res)}. " + next(f"At i = {row[0]} the mismatch made j fall back {row[3]} while i stayed put; the text is never re-read." for row in _r if row[3] != "-"))],
    complexity=[["Prefix function", "O(m)", "O(m)"], ["Search", "O(n + m)", "O(m)"], ["Naive search (worst)", "O(n * m)", "O(1)"]],
    code=[advanced.prefix_function, advanced.kmp_search],
    tips=["After a full match, continue with `j = lps[j - 1]` so overlapping matches are found.",
          "In Python, `str.find` and `in` are fast for everyday use; KMP matters in interviews and for streaming text.",
          "The prefix function alone solves 'shortest palindrome' and 'repeated substring pattern' problems."],
)

ORDER = ["arrays-dynamic-arrays", "linked-lists", "stacks", "queues", "hash-tables", "lru-cache",
         "binary-tree-traversals", "binary-search-trees", "heaps-priority-queues", "tries", "fenwick-tree", "segment-tree",
         "graph-bfs", "graph-dfs", "dijkstra-shortest-path", "topological-sort", "union-find", "minimum-spanning-tree",
         "bubble-sort", "insertion-sort", "merge-sort", "quick-sort", "heap-sort",
         "binary-search", "two-pointers", "sliding-window", "prefix-sums", "monotonic-stack", "kmp-string-matching",
         "recursion", "backtracking", "dynamic-programming-1d", "dynamic-programming-2d"]
assert sorted(ORDER) == sorted(t["slug"] for t in TOPICS), "ORDER must list every topic once"
TOPICS.sort(key=lambda t: ORDER.index(t["slug"]))

# ------------------------------------------------------------- renderers ---

for _n, _t in enumerate(TOPICS, 1):
    _t["num"] = _n
    _t["file"] = f"topics/{_n:02d}-{_t['slug']}.md"


def render_topic(t):
    out = [f"# {t['num']}. {t['title']}", "",
           "[Back to the index](../README.md)", "", t["summary"], "",
           "## How it works", "", t["explain"], "",
           "## Diagram", "", mermaid(t["diagram"]), "",
           "## Step-by-step trace", ""]
    for intro, headers, rows, outro in t["traces"]:
        out += [f"**Input:** {intro}", "", table(headers, rows), ""]
        if outro:
            out += [f"**Result:** {outro}", ""]
    out += ["## Complexity", "", table(["Operation", "Time", "Space"], t["complexity"]), "",
            "## Python reference implementation", "",
            "```python", source(*t["code"]), "```", "",
            "## Common mistakes and tips", ""]
    out += [f"- {tip}" for tip in t["tips"]]
    prev_link = f"[Previous: {TOPICS[t['num'] - 2]['title']}](../{TOPICS[t['num'] - 2]['file']})" if t["num"] > 1 else ""
    next_link = f"[Next: {TOPICS[t['num']]['title']}](../{TOPICS[t['num']]['file']})" if t["num"] < len(TOPICS) else ""
    out += ["", "---", "",
            "The trace above is generated by running the code in [`dsa/`](../dsa/) with `python3 tools/build.py`, and checked by the tests in [`tests/`](../tests/).",
            "", " | ".join(x for x in (prev_link, next_link) if x), ""]
    return "\n".join(out)


README_HEAD = """# DSA Visualized: Data Structures and Algorithms Explained with Diagrams and Step-by-Step Traces

**DSA Visualized** is a free, open-source guide to **data structures and algorithms** for students, self-taught developers and anyone preparing for **coding interviews**. Each of the {count} topics comes with a plain-English explanation, a **Mermaid diagram** that renders right on GitHub, a **step-by-step trace table** on a small concrete input, time and space **complexity**, and a short, tested **Python** reference implementation.

Every trace in this repository is produced by running the actual Python code in [`dsa/`](dsa/), and the test suite checks the code against Python's standard library and brute force. If a table says the heap looks like `[1, 3, 2, 5, 9, 8]` after six pushes, that is what the code really produced.

Last reviewed: December 2026

## Table of Contents

- [How to Use This Guide](#how-to-use-this-guide)
- [Big-O Cheat Sheet](#big-o-cheat-sheet)
- [Which Technique Should I Use?](#which-technique-should-i-use)
- [Topics](#topics)
{toc}
- [Run the Code and Tests](#run-the-code-and-tests)
- [Study Plan: 4 Weeks Through This Repo](#study-plan-4-weeks-through-this-repo)
- [Best Free Resources to Pair With This Guide](#best-free-resources-to-pair-with-this-guide)
- [FAQ](#faq)
- [Where to Go Next](#where-to-go-next)
- [Contributing](#contributing)
- [License](#license)
- [More free resources](#more-free-resources)

## How to Use This Guide

1. **Read the explanation**, then look at the diagram and predict what the algorithm will do.
2. **Cover the trace table** and work the example by hand on paper. Then compare row by row. This is the fastest way to find gaps in your understanding.
3. **Type the Python implementation yourself** instead of copying it. Run it on the same input and check that you get the same result.
4. **Change the input** in `tools/build.py`, rebuild, and watch how the trace changes (see [Run the Code and Tests](#run-the-code-and-tests)).

Topics are ordered so each one builds on earlier ones: linear structures, then trees, then graphs, then sorting, then problem-solving techniques and dynamic programming. The short version of each topic is below; click through to the full page for the trace, code and common mistakes.

## Big-O Cheat Sheet

| Structure / algorithm | Access | Search | Insert | Delete | Notes |
|---|---|---|---|---|---|
| Array / dynamic array | O(1) | O(n) | O(1) amortized at end, O(n) middle | O(n) | Contiguous memory |
| Linked list | O(n) | O(n) | O(1) after a known node | O(1) after a known node | No random access |
| Stack / queue / deque | top/ends O(1) | O(n) | O(1) | O(1) | Use `list` for stacks, `deque` for queues |
| Hash table | - | O(1) average | O(1) average | O(1) average | O(n) worst case with many collisions |
| Balanced BST | O(log n) | O(log n) | O(log n) | O(log n) | Sorted order via inorder traversal |
| Binary heap | min O(1) | O(n) | O(log n) | pop min O(log n) | Priority queue; `heapq` in Python |
| Trie | - | O(L) | O(L) | O(L) | L = word length |
| Union-find | - | find ~O(1) | union ~O(1) | - | With path compression + union by size |

| Algorithm | Time | Extra space | Stable? |
|---|---|---|---|
| Bubble sort | O(n^2), O(n) best | O(1) | yes |
| Insertion sort | O(n^2), O(n) best | O(1) | yes |
| Merge sort | O(n log n) | O(n) | yes |
| Quick sort | O(n log n) average, O(n^2) worst | O(log n) | no |
| Heap sort | O(n log n) | O(1) | no |
| Python `sorted` (Timsort) | O(n log n), O(n) on sorted runs | O(n) | yes |
| Binary search | O(log n) | O(1) | - |
| BFS / DFS | O(V + E) | O(V) | - |
| Dijkstra (binary heap) | O((V + E) log V) | O(V + E) | - |
| Topological sort | O(V + E) | O(V) | - |

**Rule of thumb from input size** (typical interview and judge limits, about 10^8 simple operations per second):

| n up to | Usually fine |
|---|---|
| 10 to 12 | O(n!) permutations, O(2^n * n) |
| 20 to 25 | O(2^n) subsets, bitmask DP |
| 500 | O(n^3) |
| 5,000 | O(n^2) |
| 10^5 to 10^6 | O(n log n) or O(n) |
| 10^9 and more | O(log n) or O(1) math |

## Which Technique Should I Use?

```mermaid
flowchart TD
    Q["Read the problem"] --> S{"Input sorted, or answer monotonic?"}
    S -->|yes| BS["Binary search or two pointers"]
    S -->|no| C{"Contiguous subarray or substring?"}
    C -->|yes| SW["Sliding window or prefix sums"]
    C -->|no| G{"Nodes and connections?"}
    G -->|yes| W{"Weighted edges?"}
    W -->|yes| DJ["Dijkstra"]
    W -->|no| DEP{"Dependencies or ordering?"}
    DEP -->|yes| TS["Topological sort"]
    DEP -->|no| BF["BFS for shortest steps, DFS or union-find for connectivity"]
    G -->|no| A{"All combinations or arrangements?"}
    A -->|yes| BT["Backtracking"]
    A -->|no| O{"Optimal count or cost with overlapping subproblems?"}
    O -->|yes| DP["Dynamic programming"]
    O -->|no| H{"Repeated min or max, or top k?"}
    H -->|yes| HP["Heap"]
    H -->|no| HM["Hash map or set, then think again"]
```

## Topics
"""

README_TAIL = """## Run the Code and Tests

Everything uses the Python standard library only (Python 3.9 or newer).

```bash
# run the test suite (algorithms vs. stdlib and brute force, traces, Mermaid lint)
python3 -m unittest discover -s tests -v

# regenerate README.md and topics/*.md from the code
python3 tools/build.py

# verify the generated pages are up to date (used by the tests too)
python3 tools/build.py --check
```

Repository layout:

| Path | What is inside |
|---|---|
| `dsa/structures.py` | Arrays, linked lists, stacks, queues, hash table, trees, BST, heap, trie, union-find |
| `dsa/graphs.py` | BFS, DFS, Dijkstra, topological sort |
| `dsa/sorting.py` | Bubble, insertion, merge, quick and heap sort |
| `dsa/techniques.py` | Binary search, two pointers, sliding window, recursion, backtracking, dynamic programming |
| `dsa/advanced.py` | LRU cache, Fenwick tree, segment tree, Kruskal MST, prefix sums, monotonic stack, KMP |
| `tools/build.py` | Topic text, diagrams and inputs; renders the Markdown pages |
| `tests/` | `unittest` tests for every algorithm and for the generated docs |
| `topics/` | One generated page per topic |

To change an example, edit its input in `tools/build.py`, run the build, and the trace tables update automatically. Do not edit files in `topics/` or this README by hand; they are overwritten by the build.

## Study Plan: 4 Weeks Through This Repo

About one hour a day. Each day: read the topic, work the trace by hand, type the code from memory, then solve two practice problems that use it.

| Week | Topics | Practice focus |
|---|---|---|
| 1 | 1 to 6: arrays, linked lists, stacks, queues, hash tables, LRU cache | Hash map counting, bracket matching, list reversal, design an LRU cache |
| 2 | 7 to 12: tree traversals, BST, heaps, tries, Fenwick tree, segment tree | Tree recursion, top-k with a heap, prefix search, range queries |
| 3 | 13 to 18 and 24 to 29: graphs, then binary search and array techniques | Grid BFS, course schedule, shortest path, windows, prefix sums |
| 4 | 19 to 23 and 30 to 33: sorting, recursion, backtracking, DP | Implement every sort once, subsets and permutations, coin change, LCS |

At the end of each week, close the guide and redraw three diagrams from memory. If you can draw it, you understand it.

## Best Free Resources to Pair With This Guide

All links checked in December 2026. "Best for" is an honest opinion, not a ranking anyone paid for.

| Resource | Type | Best for | Why |
|---|---|---|---|
| [VisuAlgo](https://visualgo.net/en/sorting) | Interactive animations | **Best pick for watching algorithms move** | Step through sorts, trees and graphs on your own input |
| [Data Structure Visualizations (USF)](https://www.cs.usfca.edu/~galles/visualization/Algorithms.html) | Interactive animations | Trees and heaps | Simple, fast, covers AVL and red-black trees too |
| [Python Tutor](https://pythontutor.com/) | Code visualizer | **Best pick for debugging your own code** | Paste the code from any topic page and watch memory and pointers change |
| [MIT 6.006 Introduction to Algorithms](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/) | University course | **Best pick for theory** | Lectures, notes and problem sets with proofs |
| [Algorithms, Part I (Princeton, Coursera)](https://www.coursera.org/learn/algorithms-part1) | Video course | Clear implementations | Union-find, sorting and search trees taught carefully |
| [Algorithms by Jeff Erickson](https://jeffe.cs.illinois.edu/teaching/algorithms/) | Free textbook | Recursion, DP and graphs in depth | Rigorous but readable, free PDF |
| [Open Data Structures](https://opendatastructures.org/) | Free textbook | How structures are built | Implementations and analysis for every classic structure |
| [CP-Algorithms](https://cp-algorithms.com/) | Reference site | **Best pick for advanced topics** | Segment trees, string algorithms, flows, number theory |
| [Competitive Programmer's Handbook](https://cses.fi/book/book.pdf) | Free PDF book | Contest techniques | Short chapters that match the CSES problem set |
| [USACO Guide](https://usaco.guide/) | Structured curriculum | Self-paced practice by level | Topic pages with ordered problems |
| [Big-O Cheat Sheet](https://www.bigocheatsheet.com/) | Reference | Quick complexity lookups | One page with common structures and sorts |

### Where to practice

| Platform | Best for | Notes |
|---|---|---|
| [LeetCode](https://leetcode.com/) | **Best pick for interview practice** | Largest set of interview-style problems |
| [NeetCode practice list](https://neetcode.io/practice) | Pattern-by-pattern practice | Problems grouped the way this guide groups techniques |
| [LeetCode Patterns](https://seanprashad.com/leetcode-patterns/) | Filtering problems by pattern | Free list tagged by technique |
| [CSES Problem Set](https://cses.fi/problemset/) | **Best pick for depth** | Classic algorithm problems, strict time limits |
| [AtCoder](https://atcoder.jp/) | Contests with clean problems | Beginner contests are a gentle start |
| [HackerRank](https://www.hackerrank.com/) | Online assessment practice | Many companies use similar platforms for screening |
| [Exercism](https://exercism.org/) | Learning a language | Mentored exercises in many languages |

## FAQ

**What is the best way to learn data structures and algorithms?**
Alternate between understanding and doing. Read one topic, trace it by hand, implement it without looking, then solve a few problems that use it. Watching videos without coding feels productive but rarely sticks.

**Which programming language is best for DSA?**
Any language you know well. Python is used here because the code is short and close to pseudocode. Learn your language's built-ins: in Python that means `list`, `dict`, `set`, `collections.deque`, `heapq` and `bisect`.

**How long does it take to learn DSA?**
Covering the 33 topics here takes about four weeks at an hour a day. Getting fast at interview problems usually takes another one to three months of regular practice.

**Do I need to know math?**
Basic algebra, logarithms (log2 of n is how many times you can halve n) and simple sums are enough for almost everything here.

**What is the difference between a data structure and an algorithm?**
A data structure is a way to organize data (a heap, a hash table). An algorithm is a step-by-step procedure (Dijkstra, merge sort). Algorithms are usually fast because they use the right data structure.

**Which sorting algorithm is the fastest?**
For general data, well-implemented O(n log n) sorts such as quicksort variants, merge sort and Timsort (Python's `sorted`) win. For small or nearly sorted data, insertion sort is very fast. Counting or radix sort can beat O(n log n) when keys are small integers.

**BFS or DFS: which should I use?**
BFS for the shortest path in an unweighted graph or anything 'minimum number of steps'. DFS for exploring everything, detecting cycles, topological order and backtracking.

**When is dynamic programming the right tool?**
When the problem asks for a count, a minimum or a maximum, and a brute-force recursion would solve the same subproblems again and again. Write that recursion first, then add memoization.

**Segment tree or Fenwick tree?**
Fenwick tree for prefix sums with point updates: less code. Segment tree when you need min/max or other aggregates, or range updates with lazy propagation.

**Do Mermaid diagrams render outside GitHub?**
GitHub, GitLab and many Markdown editors render them. Elsewhere, paste a block into the [Mermaid Live Editor](https://mermaid.live/) or read the [Mermaid documentation](https://mermaid.js.org/).

## Where to Go Next

- **Interview preparation:** pair this guide with a structured plan such as the [Tech Interview Handbook](https://www.techinterviewhandbook.org/) and the [NeetCode roadmap](https://neetcode.io/roadmap).
- **Advanced algorithms:** network flow, string hashing, suffix arrays and more on [CP-Algorithms](https://cp-algorithms.com/).
- **Competitive programming:** follow the [USACO Guide](https://usaco.guide/) and the [CSES Problem Set](https://cses.fi/problemset/).
- **Python built-ins used here:** [`heapq`](https://docs.python.org/3/library/heapq.html), [`bisect`](https://docs.python.org/3/library/bisect.html), [`collections`](https://docs.python.org/3/library/collections.html) and [`functools.cache`](https://docs.python.org/3/library/functools.html).
- **Draw your own diagrams:** GitHub's guide to [creating Mermaid diagrams in Markdown](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams).
- **Computer science beyond DSA:** [Teach Yourself Computer Science](https://teachyourselfcs.com/) suggests books and courses for every core subject.

## Contributing

Pull requests are welcome. Please keep every entry accurate:

- New topics need a reference implementation in `dsa/`, a trace function, tests in `tests/`, and an entry in `tools/build.py`.
- Keep Mermaid diagrams simple (`flowchart` or `graph` with quoted labels) so they render on GitHub.
- Run `python3 -m unittest discover -s tests` before opening a PR; it fails if generated pages are stale.
- Explanations should be short, concrete and original.

If this helped you, a star helps others find it.

## License

The code and the content in this repository are released under the [MIT License](LICENSE).

## More free resources
Part of the [Ralpberry Labs](https://github.com/Ralpberry-Labs) open-source collection. See also [Top 100 Open Source](https://github.com/Ralpberry-Labs/top-100-oss).
"""


def anchor(title):
    keep = "".join(c for c in title.lower() if c.isalnum() or c in " -")
    return keep.replace(" ", "-")


def render_readme():
    toc = []
    group = None
    for t in TOPICS:
        if t["group"] != group:
            group = t["group"]
            toc.append(f"  - **{group}**")
        heading = f"{t['num']}. {t['title']}"
        toc.append(f"    - [{heading}](#{anchor(heading)})")
    out = [README_HEAD.replace("{count}", str(len(TOPICS))).replace("{toc}", "\n".join(toc))]
    group = None
    for t in TOPICS:
        if t["group"] != group:
            group = t["group"]
            out.append(f"### {group}\n")
        out.append(f"#### {t['num']}. {t['title']}\n")
        out.append(t["summary"] + "\n")
        out.append(mermaid(t["diagram"]) + "\n")
        main = t["complexity"][0]
        out.append(f"**Complexity:** {main[0]}: {main[1]} time, {main[2]} space. "
                   f"[Full explanation, step-by-step trace and Python code]({t['file']})\n")
    out.append(README_TAIL)
    return "\n".join(out)


def outputs():
    files = {os.path.join(ROOT, t["file"]): render_topic(t) for t in TOPICS}
    files[os.path.join(ROOT, "README.md")] = render_readme()
    return files


def main(argv):
    check = "--check" in argv
    stale = []
    for path, text in outputs().items():
        if check:
            try:
                with open(path, encoding="utf-8") as f:
                    if f.read() != text:
                        stale.append(path)
            except FileNotFoundError:
                stale.append(path)
        else:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
    if check:
        if stale:
            print("stale generated files:\n  " + "\n  ".join(os.path.relpath(p, ROOT) for p in stale))
            return 1
        print("generated files are up to date")
        return 0
    print(f"wrote README.md and {len(TOPICS)} topic pages")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
