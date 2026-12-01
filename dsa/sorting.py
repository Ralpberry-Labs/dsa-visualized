"""Sorting algorithms with step-by-step traces. All sort ascending."""

from .structures import fmt


def bubble_sort(a):
    a = list(a)
    n = len(a)
    for end in range(n - 1, 0, -1):
        swapped = False
        for i in range(end):
            if a[i] > a[i + 1]:
                a[i], a[i + 1] = a[i + 1], a[i]
                swapped = True
        if not swapped:
            break                      # already sorted: stop early
    return a


def trace_bubble_sort(values):
    a = list(values)
    headers = ["Pass", "Swaps made", "Array after pass", "Sorted tail"]
    rows = [["start", "-", fmt(a), "[]"]]
    n = len(a)
    for p, end in enumerate(range(n - 1, 0, -1), 1):
        swaps = []
        for i in range(end):
            if a[i] > a[i + 1]:
                swaps.append(f"{a[i]}<->{a[i + 1]}")
                a[i], a[i + 1] = a[i + 1], a[i]
        rows.append([str(p), ", ".join(swaps) or "none (stop early)", fmt(a), fmt(a[end:])])
        if not swaps:
            break
    return headers, rows, a


def insertion_sort(a):
    a = list(a)
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]            # shift bigger items right
            j -= 1
        a[j + 1] = key
    return a


def trace_insertion_sort(values):
    a = list(values)
    headers = ["i", "key", "Shifted right", "Inserted at", "Array after"]
    rows = [["start", "-", "-", "-", fmt(a)]]
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        shifted = []
        while j >= 0 and a[j] > key:
            shifted.append(a[j])
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
        rows.append([str(i), str(key), fmt(shifted) if shifted else "none", str(j + 1), fmt(a)])
    return headers, rows, a


def merge_sort(a):
    if len(a) <= 1:
        return list(a)
    mid = len(a) // 2
    left, right = merge_sort(a[:mid]), merge_sort(a[mid:])
    return merge(left, right)


def merge(left, right):
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:        # <= keeps the sort stable
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out


def trace_merge_sort(values):
    headers = ["Step", "Depth", "Merge left", "Merge right", "Result"]
    rows = []

    def go(a, depth):
        if len(a) <= 1:
            return list(a)
        mid = len(a) // 2
        left, right = go(a[:mid], depth + 1), go(a[mid:], depth + 1)
        merged = merge(left, right)
        rows.append([str(len(rows) + 1), str(depth), fmt(left), fmt(right), fmt(merged)])
        return merged

    result = go(list(values), 0)
    return headers, rows, result


def quick_sort(a):
    a = list(a)

    def partition(lo, hi):             # Lomuto: last element is the pivot
        pivot = a[hi]
        i = lo
        for j in range(lo, hi):
            if a[j] < pivot:
                a[i], a[j] = a[j], a[i]
                i += 1
        a[i], a[hi] = a[hi], a[i]
        return i

    def sort(lo, hi):
        if lo < hi:
            p = partition(lo, hi)
            sort(lo, p - 1)
            sort(p + 1, hi)

    sort(0, len(a) - 1)
    return a


def trace_quick_sort(values):
    a = list(values)
    headers = ["Call", "Range lo..hi", "Subarray before", "Pivot", "Pivot final index", "Whole array after"]
    rows = []

    def partition(lo, hi):
        pivot = a[hi]
        i = lo
        for j in range(lo, hi):
            if a[j] < pivot:
                a[i], a[j] = a[j], a[i]
                i += 1
        a[i], a[hi] = a[hi], a[i]
        return i

    def sort(lo, hi):
        if lo < hi:
            before = fmt(a[lo:hi + 1])
            pivot = a[hi]
            p = partition(lo, hi)
            rows.append([str(len(rows) + 1), f"{lo}..{hi}", before, str(pivot), str(p), fmt(a)])
            sort(lo, p - 1)
            sort(p + 1, hi)

    sort(0, len(a) - 1)
    return headers, rows, a


def _sift_down_max(a, i, n):
    while True:
        left, right, largest = 2 * i + 1, 2 * i + 2, i
        if left < n and a[left] > a[largest]:
            largest = left
        if right < n and a[right] > a[largest]:
            largest = right
        if largest == i:
            return
        a[i], a[largest] = a[largest], a[i]
        i = largest


def heap_sort(a):
    a = list(a)
    n = len(a)
    for i in range(n // 2 - 1, -1, -1):  # build a max-heap bottom up
        _sift_down_max(a, i, n)
    for end in range(n - 1, 0, -1):
        a[0], a[end] = a[end], a[0]      # move the max to its final place
        _sift_down_max(a, 0, end)
    return a


def trace_heap_sort(values):
    a = list(values)
    n = len(a)
    headers = ["Phase", "Action", "Heap part", "Sorted part"]
    rows = [["start", "-", fmt(a), "[]"]]
    for i in range(n // 2 - 1, -1, -1):
        _sift_down_max(a, i, n)
        rows.append(["build", f"sift down index {i}", fmt(a), "[]"])
    for end in range(n - 1, 0, -1):
        top = a[0]
        a[0], a[end] = a[end], a[0]
        _sift_down_max(a, 0, end)
        rows.append(["extract", f"swap max {top} to index {end}, sift down", fmt(a[:end]), fmt(a[end:])])
    return headers, rows, a
