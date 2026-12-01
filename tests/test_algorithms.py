"""Tests for every reference implementation, using only the standard library.

Each algorithm is checked against Python built-ins or a brute-force answer
on many random inputs, and each trace function must agree with the clean
implementation it illustrates.
"""

import bisect
import heapq
import itertools
import os
import random
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from dsa import graphs, sorting, structures, techniques  # noqa: E402

RNG = random.Random(2026)


def random_lists(count=200, max_len=12, lo=-20, hi=20):
    for _ in range(count):
        yield [RNG.randint(lo, hi) for _ in range(RNG.randint(0, max_len))]


class TestArraysAndLists(unittest.TestCase):
    def test_dynamic_array(self):
        arr = structures.DynamicArray()
        for i in range(100):
            arr.append(i)
        self.assertEqual([arr[i] for i in range(len(arr))], list(range(100)))
        self.assertEqual(arr.capacity, 128)
        with self.assertRaises(IndexError):
            arr[100]

    def test_dynamic_array_trace_copies(self):
        _, rows, copies = structures.trace_dynamic_array([10, 20, 30, 40, 50])
        self.assertEqual(copies, 1 + 2 + 4)
        self.assertEqual(rows[-1][4], "8")

    def test_reverse_list(self):
        for values in random_lists():
            head = structures.reverse_list(structures.build_list(values))
            self.assertEqual(structures.list_values(head), values[::-1])
            self.assertEqual(structures.trace_reverse_list(values)[2], values[::-1])


class TestStacksQueuesHashing(unittest.TestCase):
    def brute_balanced(self, s):
        prev = None
        while prev != s:
            prev = s
            s = s.replace("()", "").replace("[]", "").replace("{}", "")
        return s == ""

    def test_is_balanced(self):
        for n in range(0, 7):
            for chars in itertools.product("()[]{}", repeat=n):
                s = "".join(chars)
                self.assertEqual(structures.is_balanced(s), self.brute_balanced(s), s)
        for s in ["{[()()]}", "([)]", "((", "))", "", "a(b)c"]:
            self.assertEqual(structures.trace_is_balanced(s)[2], structures.is_balanced(s), s)

    def test_two_stack_queue(self):
        from collections import deque
        for _ in range(200):
            q, ref = structures.TwoStackQueue(), deque()
            for _ in range(30):
                if ref and RNG.random() < 0.4:
                    self.assertEqual(q.dequeue(), ref.popleft())
                else:
                    v = RNG.randint(0, 99)
                    q.enqueue(v)
                    ref.append(v)
        with self.assertRaises(IndexError):
            structures.TwoStackQueue().dequeue()

    def test_hash_table_matches_dict(self):
        for _ in range(100):
            table, ref = structures.HashTable(RNG.randint(1, 7)), {}
            for _ in range(40):
                k = "".join(RNG.choice("abcde") for _ in range(RNG.randint(1, 3)))
                v = RNG.randint(0, 9)
                table.put(k, v)
                ref[k] = v
            for k, v in ref.items():
                self.assertEqual(table.get(k), v)
            self.assertEqual(table.size, len(ref))
            with self.assertRaises(KeyError):
                table.get("zzzz")

    def test_hash_example_has_collisions(self):
        buckets = [structures.string_hash(k) % 5 for k in ["cat", "dog", "bird", "fish", "cow"]]
        self.assertEqual(buckets, [2, 4, 2, 1, 4])


class TestTrees(unittest.TestCase):
    def test_traversals(self):
        root = structures.build_tree([1, 2, 3, 4, 5, None, 6])
        self.assertEqual(structures.preorder(root), [1, 2, 4, 5, 3, 6])
        self.assertEqual(structures.inorder(root), [4, 2, 5, 1, 3, 6])
        self.assertEqual(structures.postorder(root), [4, 5, 2, 6, 3, 1])
        self.assertEqual(structures.level_order(root), [1, 2, 3, 4, 5, 6])
        self.assertEqual(structures.inorder_iterative(root), structures.inorder(root))
        self.assertEqual(structures.trace_inorder_iterative(root)[2], structures.inorder(root))

    def test_bst_inorder_is_sorted(self):
        for values in random_lists():
            bst = structures.BST()
            for v in values:
                bst.insert(v)
            self.assertEqual(structures.inorder(bst.root), sorted(values))
            for probe in range(-22, 23):
                self.assertEqual(bst.contains(probe), probe in values)

    def test_min_heap(self):
        for values in random_lists():
            heap, ref = structures.MinHeap(), []
            for v in values:
                heap.push(v)
                heapq.heappush(ref, v)
                self.assertEqual(heap.a, ref)  # same sift-up as heapq
            out = [heap.pop()[0] for _ in values]
            self.assertEqual(out, sorted(values))

    def test_trie(self):
        words = ["".join(RNG.choice("abc") for _ in range(RNG.randint(1, 4))) for _ in range(30)]
        trie = structures.Trie()
        for w in words:
            trie.insert(w)
        for probe in ("".join(p) for n in range(1, 5) for p in itertools.product("abcd", repeat=n)):
            self.assertEqual(trie.search(probe), probe in words)
            self.assertEqual(trie.starts_with(probe), any(w.startswith(probe) for w in words))


class TestGraphs(unittest.TestCase):
    GRAPH = {"A": ["B", "C"], "B": ["A", "D", "E"], "C": ["A", "F"], "D": ["B"], "E": ["B", "F"], "F": ["C", "E"]}

    def test_bfs_and_dfs_example(self):
        order, dist = graphs.bfs(self.GRAPH, "A")
        self.assertEqual(order, ["A", "B", "C", "D", "E", "F"])
        self.assertEqual(dist, {"A": 0, "B": 1, "C": 1, "D": 2, "E": 2, "F": 2})
        self.assertEqual(graphs.trace_bfs(self.GRAPH, "A")[2], order)
        self.assertEqual(graphs.dfs(self.GRAPH, "A"), ["A", "B", "D", "E", "F", "C"])
        self.assertEqual(graphs.trace_dfs(self.GRAPH, "A")[2], graphs.dfs(self.GRAPH, "A"))

    def random_weighted(self, n):
        g = {i: [] for i in range(n)}
        for u in range(n):
            for v in range(n):
                if u != v and RNG.random() < 0.3:
                    g[u].append((v, RNG.randint(0, 9)))
        return g

    def bellman_ford(self, g, s):
        dist = {s: 0}
        for _ in range(len(g)):
            for u in g:
                if u in dist:
                    for v, w in g[u]:
                        if dist[u] + w < dist.get(v, float("inf")):
                            dist[v] = dist[u] + w
        return dist

    def test_dijkstra_vs_bellman_ford(self):
        for _ in range(200):
            g = self.random_weighted(RNG.randint(1, 7))
            self.assertEqual(graphs.dijkstra(g, 0), self.bellman_ford(g, 0))
            self.assertEqual(graphs.trace_dijkstra(g, 0, list(g))[2], graphs.dijkstra(g, 0))

    def test_bfs_distances_match_unit_dijkstra(self):
        for _ in range(100):
            g = self.random_weighted(RNG.randint(1, 7))
            unweighted = {u: [v for v, _ in g[u]] for u in g}
            unit = {u: [(v, 1) for v in unweighted[u]] for u in g}
            self.assertEqual(graphs.bfs(unweighted, 0)[1], graphs.dijkstra(unit, 0))

    def test_topological_sort(self):
        for _ in range(200):
            n = RNG.randint(1, 8)
            perm = list(range(n))
            RNG.shuffle(perm)
            g = {i: [] for i in range(n)}
            for a in range(n):
                for b in range(a + 1, n):
                    if RNG.random() < 0.3:
                        g[perm[a]].append(perm[b])
            order = graphs.topological_sort(g)
            pos = {v: i for i, v in enumerate(order)}
            self.assertEqual(sorted(order), list(range(n)))
            for u in g:
                for v in g[u]:
                    self.assertLess(pos[u], pos[v])
            self.assertEqual(graphs.trace_topological_sort(g)[2], order)
        with self.assertRaises(ValueError):
            graphs.topological_sort({"x": ["y"], "y": ["x"]})

    def test_union_find(self):
        for _ in range(200):
            n = RNG.randint(1, 10)
            uf = structures.UnionFind(n)
            groups = [{i} for i in range(n)]
            for _ in range(15):
                a, b = RNG.randrange(n), RNG.randrange(n)
                ga = next(g for g in groups if a in g)
                gb = next(g for g in groups if b in g)
                merged = uf.union(a, b)
                self.assertEqual(merged, ga is not gb)
                if ga is not gb:
                    groups.remove(gb)
                    ga |= gb
            for a in range(n):
                for b in range(n):
                    same = any(a in g and b in g for g in groups)
                    self.assertEqual(uf.find(a) == uf.find(b), same)


class TestSorting(unittest.TestCase):
    SORTS = [sorting.bubble_sort, sorting.insertion_sort, sorting.merge_sort, sorting.quick_sort, sorting.heap_sort]
    TRACES = [sorting.trace_bubble_sort, sorting.trace_insertion_sort, sorting.trace_merge_sort,
              sorting.trace_quick_sort, sorting.trace_heap_sort]

    def test_sorts_match_sorted(self):
        for values in random_lists(300):
            for sort in self.SORTS:
                self.assertEqual(sort(values), sorted(values), sort.__name__)
            for trace in self.TRACES:
                self.assertEqual(trace(values)[2], sorted(values), trace.__name__)

    def test_inputs_not_mutated(self):
        values = [3, 1, 2]
        for sort in self.SORTS:
            sort(values)
        self.assertEqual(values, [3, 1, 2])

    def test_merge_sort_is_stable(self):
        pairs = [(RNG.randint(0, 3), i) for i in range(30)]

        class Key:
            def __init__(self, p):
                self.p = p

            def __le__(self, other):
                return self.p[0] <= other.p[0]

        out = [k.p for k in sorting.merge_sort([Key(p) for p in pairs])]
        self.assertEqual(out, sorted(pairs, key=lambda p: p[0]))


class TestTechniques(unittest.TestCase):
    def test_binary_search(self):
        for values in random_lists():
            a = sorted(set(values))
            for t in range(-22, 23):
                i = techniques.binary_search(a, t)
                self.assertEqual(i, a.index(t) if t in a else -1)
                self.assertEqual(techniques.trace_binary_search(a, t)[2], i)
                if i == -1:
                    last = techniques.trace_binary_search(a, t)[1][-1]
                    self.assertEqual(int(last[1]), bisect.bisect_left(a, t))

    def test_pair_with_sum(self):
        for values in random_lists():
            a = sorted(values)
            for target in range(-40, 41, 3):
                res = techniques.pair_with_sum(a, target)
                exists = any(a[i] + a[j] == target for i in range(len(a)) for j in range(i + 1, len(a)))
                self.assertEqual(res is not None, exists)
                if res:
                    i, j = res
                    self.assertTrue(i < j and a[i] + a[j] == target)
                self.assertEqual(techniques.trace_pair_with_sum(a, target)[2], res)

    def test_longest_unique_substring(self):
        for _ in range(300):
            s = "".join(RNG.choice("abcd") for _ in range(RNG.randint(0, 12)))
            brute = max([j - i for i in range(len(s)) for j in range(i + 1, len(s) + 1)
                         if len(set(s[i:j])) == j - i] or [0])
            self.assertEqual(techniques.longest_unique_substring(s), brute, s)
            self.assertEqual(techniques.trace_longest_unique_substring(s)[2], brute)

    def test_factorial(self):
        import math
        for n in range(0, 15):
            self.assertEqual(techniques.factorial(n), math.factorial(n))
        self.assertEqual(techniques.trace_factorial(4)[2], 24)

    def test_subsets(self):
        for n in range(0, 7):
            nums = list(range(1, n + 1))
            got = techniques.subsets(nums)
            expected = [list(c) for k in range(n + 1) for c in itertools.combinations(nums, k)]
            self.assertEqual(sorted(got), sorted(expected))
            self.assertEqual(techniques.trace_subsets(nums)[2], got)

    def brute_coin(self, coins, amount):
        best = None
        for k in range(0, amount + 1):
            for combo in itertools.combinations_with_replacement(coins, k):
                if sum(combo) == amount:
                    return k
        return -1 if best is None else best

    def test_coin_change(self):
        for _ in range(150):
            coins = sorted(set(RNG.randint(1, 9) for _ in range(RNG.randint(1, 3))))
            amount = RNG.randint(0, 15)
            expected = self.brute_coin(coins, amount)
            self.assertEqual(techniques.coin_change(coins, amount), expected, (coins, amount))
            _, _, value, used = techniques.trace_coin_change(coins, amount)
            self.assertEqual(value, expected)
            if expected > 0:
                self.assertEqual(sum(used), amount)
                self.assertEqual(len(used), expected)
        self.assertEqual(techniques.coin_change([1, 3, 4], 6), 2)

    def test_lcs(self):
        def is_subseq(sub, s):
            it = iter(s)
            return all(c in it for c in sub)

        for _ in range(200):
            x = "".join(RNG.choice("ABC") for _ in range(RNG.randint(0, 7)))
            y = "".join(RNG.choice("ABC") for _ in range(RNG.randint(0, 7)))
            brute = 0
            for k in range(len(x), 0, -1):
                if any(is_subseq(c, y) for c in itertools.combinations(x, k)):
                    brute = k
                    break
            self.assertEqual(techniques.lcs(x, y), brute)
            _, _, length, seq = techniques.lcs_table(x, y)
            self.assertEqual(length, brute)
            self.assertEqual(len(seq), brute)
            self.assertTrue(is_subseq(seq, x) and is_subseq(seq, y))
        self.assertEqual(techniques.lcs("ABCBDAB", "BDCABA"), 4)


if __name__ == "__main__":
    unittest.main()
