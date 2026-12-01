"""Interview-favorite structures and techniques beyond the basics:
LRU cache, Fenwick tree, segment tree, Kruskal's MST, prefix sums,
monotonic stack and KMP string matching. Each has a trace function."""

from .structures import UnionFind, fmt


# -------------------------------------------------------------- LRU cache ---

class _Node:
    def __init__(self, key=None, value=None):
        self.key, self.value = key, value
        self.prev = self.next = None


class LRUCache:
    """Hash map + doubly linked list. Most recently used sits next to `tail`."""

    def __init__(self, capacity):
        self.capacity = capacity
        self.map = {}
        self.head, self.tail = _Node(), _Node()   # sentinels
        self.head.next, self.tail.prev = self.tail, self.head

    def _unlink(self, node):
        node.prev.next, node.next.prev = node.next, node.prev

    def _push_back(self, node):                    # mark as most recent
        node.prev, node.next = self.tail.prev, self.tail
        self.tail.prev.next = node
        self.tail.prev = node

    def get(self, key):
        node = self.map.get(key)
        if node is None:
            return -1
        self._unlink(node)
        self._push_back(node)
        return node.value

    def put(self, key, value):
        """Insert or update; returns the evicted key or None."""
        if key in self.map:
            node = self.map[key]
            node.value = value
            self._unlink(node)
            self._push_back(node)
            return None
        evicted = None
        if len(self.map) == self.capacity:
            lru = self.head.next                   # least recently used
            self._unlink(lru)
            del self.map[lru.key]
            evicted = lru.key
        node = _Node(key, value)
        self.map[key] = node
        self._push_back(node)
        return evicted

    def keys_lru_to_mru(self):
        out, node = [], self.head.next
        while node is not self.tail:
            out.append(node.key)
            node = node.next
        return out


def trace_lru(capacity, ops):
    cache = LRUCache(capacity)
    headers = ["Operation", "Returns", "Evicted", "Keys (least -> most recent)"]
    rows, results = [], []
    for op in ops:
        if op[0] == "put":
            ev = cache.put(op[1], op[2])
            rows.append([f"put({op[1]}, {op[2]})", "-", "-" if ev is None else str(ev), fmt(cache.keys_lru_to_mru())])
        else:
            val = cache.get(op[1])
            results.append(val)
            rows.append([f"get({op[1]})", str(val), "-", fmt(cache.keys_lru_to_mru())])
    return headers, rows, results


# ----------------------------------------------------------- Fenwick tree ---

class FenwickTree:
    """Binary indexed tree over positions 1..n: point add, prefix sum."""

    def __init__(self, n):
        self.tree = [0] * (n + 1)

    @classmethod
    def from_list(cls, values):
        ft = cls(len(values))
        for i, v in enumerate(values, 1):
            ft.add(i, v)
        return ft

    def add(self, i, delta):
        while i < len(self.tree):
            self.tree[i] += delta
            i += i & -i          # jump to the next node that covers i

    def prefix_sum(self, i):
        total = 0
        while i > 0:
            total += self.tree[i]
            i -= i & -i          # drop the lowest set bit
        return total

    def range_sum(self, left, right):
        return self.prefix_sum(right) - self.prefix_sum(left - 1)


def trace_fenwick_query(ft, i):
    headers = ["i", "i in binary", "covers positions", "tree[i]", "running total", "next i = i - lowbit(i)"]
    rows, total = [], 0
    while i > 0:
        low = i & -i
        total += ft.tree[i]
        rows.append([str(i), format(i, "b"), f"{i - low + 1}..{i}", str(ft.tree[i]), str(total), str(i - low)])
        i -= low
    return headers, rows, total


def trace_fenwick_add(ft, i, delta):
    headers = ["i", "i in binary", "covers positions", "tree[i] after", "next i = i + lowbit(i)"]
    rows = []
    n = len(ft.tree) - 1
    while i <= n:
        low = i & -i
        ft.tree[i] += delta
        nxt = i + low
        rows.append([str(i), format(i, "b"), f"{i - low + 1}..{i}", str(ft.tree[i]),
                     str(nxt) + (" (past n, stop)" if nxt > n else "")])
        i = nxt
    return headers, rows


# ------------------------------------------------------------ segment tree ---

class SegmentTree:
    """Range-sum segment tree with point updates (recursive, 1-indexed nodes)."""

    def __init__(self, values):
        self.n = len(values)
        self.sums = [0] * (4 * max(1, self.n))
        if self.n:
            self._build(values, 1, 0, self.n - 1)

    def _build(self, values, node, lo, hi):
        if lo == hi:
            self.sums[node] = values[lo]
            return
        mid = (lo + hi) // 2
        self._build(values, 2 * node, lo, mid)
        self._build(values, 2 * node + 1, mid + 1, hi)
        self.sums[node] = self.sums[2 * node] + self.sums[2 * node + 1]

    def update(self, index, value, node=1, lo=0, hi=None):
        hi = self.n - 1 if hi is None else hi
        if lo == hi:
            self.sums[node] = value
            return
        mid = (lo + hi) // 2
        if index <= mid:
            self.update(index, value, 2 * node, lo, mid)
        else:
            self.update(index, value, 2 * node + 1, mid + 1, hi)
        self.sums[node] = self.sums[2 * node] + self.sums[2 * node + 1]

    def query(self, left, right, node=1, lo=0, hi=None):
        """Sum of values[left..right], inclusive."""
        hi = self.n - 1 if hi is None else hi
        if right < lo or hi < left:
            return 0                                  # no overlap
        if left <= lo and hi <= right:
            return self.sums[node]                    # full cover
        mid = (lo + hi) // 2                          # partial: ask both children
        return (self.query(left, right, 2 * node, lo, mid) +
                self.query(left, right, 2 * node + 1, mid + 1, hi))


def trace_segment_query(st, left, right):
    headers = ["Visit", "Node range", "Node sum", "Case", "Contributes"]
    rows = []

    def go(node, lo, hi):
        if right < lo or hi < left:
            rows.append([str(len(rows) + 1), f"{lo}..{hi}", str(st.sums[node]), "no overlap", "0"])
            return 0
        if left <= lo and hi <= right:
            rows.append([str(len(rows) + 1), f"{lo}..{hi}", str(st.sums[node]), "fully inside", str(st.sums[node])])
            return st.sums[node]
        rows.append([str(len(rows) + 1), f"{lo}..{hi}", str(st.sums[node]), "partial, split", "-"])
        mid = (lo + hi) // 2
        return go(2 * node, lo, mid) + go(2 * node + 1, mid + 1, hi)

    total = go(1, 0, st.n - 1)
    return headers, rows, total


# ------------------------------------------------------------ Kruskal MST ---

def kruskal(n, edges):
    """edges: list of (weight, u, v). Returns (total weight, chosen edges)."""
    uf = UnionFind(n)
    total, chosen = 0, []
    for w, u, v in sorted(edges):
        if uf.union(u, v):          # skip edges that would close a cycle
            total += w
            chosen.append((w, u, v))
            if len(chosen) == n - 1:
                break
    return total, chosen


def trace_kruskal(n, edges, names):
    uf = UnionFind(n)
    headers = ["Edge (sorted by weight)", "Weight", "Decision", "MST weight so far"]
    rows, total, chosen = [], 0, []
    for w, u, v in sorted(edges):
        if len(chosen) == n - 1:
            rows.append([f"{names[u]} - {names[v]}", str(w), "not needed: tree already has n - 1 edges", str(total)])
            continue
        if uf.union(u, v):
            total += w
            chosen.append((w, u, v))
            rows.append([f"{names[u]} - {names[v]}", str(w), "take it (joins two components)", str(total)])
        else:
            rows.append([f"{names[u]} - {names[v]}", str(w), "skip: same component, would form a cycle", str(total)])
    return headers, rows, total, chosen


# ------------------------------------------------------------ prefix sums ---

def count_subarrays_with_sum(nums, k):
    """Number of contiguous subarrays summing to k (works with negatives)."""
    seen = {0: 1}          # prefix sum -> how many times seen
    prefix = count = 0
    for x in nums:
        prefix += x
        count += seen.get(prefix - k, 0)
        seen[prefix] = seen.get(prefix, 0) + 1
    return count


def trace_count_subarrays_with_sum(nums, k):
    headers = ["i", "num", "prefix", "need prefix - k", "times seen", "count", "seen map after"]
    rows = []
    seen = {0: 1}
    prefix = count = 0
    for i, x in enumerate(nums):
        prefix += x
        hits = seen.get(prefix - k, 0)
        count += hits
        seen[prefix] = seen.get(prefix, 0) + 1
        rows.append([str(i), str(x), str(prefix), str(prefix - k), str(hits), str(count),
                     ", ".join(f"{p}:{c}" for p, c in sorted(seen.items()))])
    return headers, rows, count


# --------------------------------------------------------- monotonic stack ---

def next_greater(nums):
    """For each item, the next item to its right that is larger, or -1."""
    result = [-1] * len(nums)
    stack = []                                  # indices, values decreasing
    for i, x in enumerate(nums):
        while stack and nums[stack[-1]] < x:
            result[stack.pop()] = x             # x is the answer for that index
        stack.append(i)
    return result


def trace_next_greater(nums):
    headers = ["i", "value", "Resolved (index gets value)", "Stack of values after", "result"]
    rows = []
    result = [-1] * len(nums)
    stack = []
    for i, x in enumerate(nums):
        resolved = []
        while stack and nums[stack[-1]] < x:
            j = stack.pop()
            result[j] = x
            resolved.append(f"index {j} gets {x}")
        stack.append(i)
        rows.append([str(i), str(x), "; ".join(resolved) or "none", fmt([nums[j] for j in stack]), fmt(result)])
    return headers, rows, result


# -------------------------------------------------------------------- KMP ---

def prefix_function(pattern):
    """lps[i] = length of the longest proper prefix of pattern[:i+1] that is also its suffix."""
    lps = [0] * len(pattern)
    k = 0
    for i in range(1, len(pattern)):
        while k and pattern[i] != pattern[k]:
            k = lps[k - 1]
        if pattern[i] == pattern[k]:
            k += 1
        lps[i] = k
    return lps


def kmp_search(text, pattern):
    """Start indices of every occurrence of pattern in text."""
    if not pattern:
        return list(range(len(text) + 1))
    lps, matches, j = prefix_function(pattern), [], 0
    for i, ch in enumerate(text):
        while j and ch != pattern[j]:
            j = lps[j - 1]                      # fall back instead of restarting
        if ch == pattern[j]:
            j += 1
        if j == len(pattern):
            matches.append(i - j + 1)
            j = lps[j - 1]
    return matches


def trace_kmp(text, pattern):
    lps = prefix_function(pattern)
    headers = ["i", "text[i]", "j before", "Fallbacks", "j after", "Event"]
    rows, matches, j = [], [], 0
    for i, ch in enumerate(text):
        before, falls = j, []
        while j and ch != pattern[j]:
            falls.append(f"{j}->{lps[j - 1]}")
            j = lps[j - 1]
        if ch == pattern[j]:
            j += 1
        event = ""
        if j == len(pattern):
            matches.append(i - j + 1)
            event = f"match at {i - j + 1}"
            j = lps[j - 1]
        rows.append([str(i), ch, str(before), ", ".join(falls) or "-", str(j), event or "-"])
    return headers, rows, matches, lps
