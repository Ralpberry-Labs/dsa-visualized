"""Tests for dsa/advanced.py against brute force and the standard library."""

import itertools
import os
import random
import sys
import unittest
from collections import OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from dsa import advanced  # noqa: E402

RNG = random.Random(1127)


class TestAdvanced(unittest.TestCase):
    def test_lru_matches_ordered_dict(self):
        for _ in range(200):
            cap = RNG.randint(1, 4)
            cache, ref = advanced.LRUCache(cap), OrderedDict()
            for _ in range(40):
                k = RNG.randint(0, 6)
                if RNG.random() < 0.5:
                    expected = ref[k] if k in ref else -1
                    if k in ref:
                        ref.move_to_end(k)
                    self.assertEqual(cache.get(k), expected)
                else:
                    v = RNG.randint(0, 99)
                    if k in ref:
                        ref.move_to_end(k)
                    ref[k] = v
                    evicted = None
                    if len(ref) > cap:
                        evicted = ref.popitem(last=False)[0]
                    self.assertEqual(cache.put(k, v), evicted)
                self.assertEqual(cache.keys_lru_to_mru(), list(ref))

    def test_lru_example(self):
        ops = [("put", 1, 1), ("put", 2, 2), ("get", 1), ("put", 3, 3), ("get", 2), ("put", 4, 4),
               ("get", 1), ("get", 3), ("get", 4)]
        self.assertEqual(advanced.trace_lru(2, ops)[2], [1, -1, -1, 3, 4])

    def test_fenwick(self):
        for _ in range(200):
            vals = [RNG.randint(-9, 9) for _ in range(RNG.randint(1, 15))]
            ft = advanced.FenwickTree.from_list(vals)
            for _ in range(10):
                i = RNG.randint(1, len(vals))
                d = RNG.randint(-5, 5)
                if RNG.random() < 0.5:
                    advanced.trace_fenwick_add(ft, i, d)
                else:
                    ft.add(i, d)
                vals[i - 1] += d
                for r in range(len(vals) + 1):
                    self.assertEqual(ft.prefix_sum(r), sum(vals[:r]))
                    self.assertEqual(advanced.trace_fenwick_query(ft, r)[2], sum(vals[:r]))
                lo = RNG.randint(1, len(vals))
                hi = RNG.randint(lo, len(vals))
                self.assertEqual(ft.range_sum(lo, hi), sum(vals[lo - 1:hi]))

    def test_segment_tree(self):
        for _ in range(200):
            vals = [RNG.randint(-9, 9) for _ in range(RNG.randint(1, 13))]
            st = advanced.SegmentTree(vals)
            for _ in range(10):
                i = RNG.randrange(len(vals))
                vals[i] = RNG.randint(-9, 9)
                st.update(i, vals[i])
                lo = RNG.randrange(len(vals))
                hi = RNG.randint(lo, len(vals) - 1)
                self.assertEqual(st.query(lo, hi), sum(vals[lo:hi + 1]))
                self.assertEqual(advanced.trace_segment_query(st, lo, hi)[2], sum(vals[lo:hi + 1]))

    def brute_mst(self, n, edges):
        best = None
        for combo in itertools.combinations(edges, n - 1):
            parent = list(range(n))

            def find(x):
                while parent[x] != x:
                    x = parent[x]
                return x

            ok = True
            for _, u, v in combo:
                ru, rv = find(u), find(v)
                if ru == rv:
                    ok = False
                    break
                parent[ru] = rv
            if ok:
                w = sum(e[0] for e in combo)
                best = w if best is None else min(best, w)
        return best

    def test_kruskal(self):
        for _ in range(150):
            n = RNG.randint(2, 6)
            edges = [(RNG.randint(1, 9), u, u + 1) for u in range(n - 1)]  # keep it connected
            for _ in range(RNG.randint(0, 6)):
                u, v = RNG.sample(range(n), 2)
                edges.append((RNG.randint(1, 9), min(u, v), max(u, v)))
            total, chosen = advanced.kruskal(n, edges)
            self.assertEqual(len(chosen), n - 1)
            self.assertEqual(total, self.brute_mst(n, edges))
            self.assertEqual(advanced.trace_kruskal(n, edges, [str(i) for i in range(n)])[2], total)

    def test_subarray_sum(self):
        for _ in range(300):
            nums = [RNG.randint(-3, 3) for _ in range(RNG.randint(0, 10))]
            k = RNG.randint(-4, 4)
            brute = sum(1 for i in range(len(nums)) for j in range(i + 1, len(nums) + 1) if sum(nums[i:j]) == k)
            self.assertEqual(advanced.count_subarrays_with_sum(nums, k), brute)
            self.assertEqual(advanced.trace_count_subarrays_with_sum(nums, k)[2], brute)

    def test_next_greater(self):
        for _ in range(300):
            nums = [RNG.randint(0, 6) for _ in range(RNG.randint(0, 10))]
            brute = [next((y for y in nums[i + 1:] if y > x), -1) for i, x in enumerate(nums)]
            self.assertEqual(advanced.next_greater(nums), brute)
            self.assertEqual(advanced.trace_next_greater(nums)[2], brute)

    def test_kmp(self):
        for _ in range(500):
            text = "".join(RNG.choice("ab") for _ in range(RNG.randint(0, 15)))
            pat = "".join(RNG.choice("ab") for _ in range(RNG.randint(1, 4)))
            brute = [i for i in range(len(text) - len(pat) + 1) if text[i:i + len(pat)] == pat]
            self.assertEqual(advanced.kmp_search(text, pat), brute)
            self.assertEqual(advanced.trace_kmp(text, pat)[2], brute)
            lps = advanced.prefix_function(pat)
            for i in range(len(pat)):
                s = pat[:i + 1]
                best = max(L for L in range(len(s)) if s[:L] == s[len(s) - L:])
                self.assertEqual(lps[i], best)


if __name__ == "__main__":
    unittest.main()
