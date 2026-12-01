"""Searching, pointer techniques, recursion, backtracking and dynamic programming."""

from .structures import fmt


def binary_search(a, target):
    """Return the index of target in sorted list a, or -1."""
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] == target:
            return mid
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


def trace_binary_search(a, target):
    headers = ["Step", "lo", "hi", "mid", "a[mid]", "Decision"]
    rows = []
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        row = [str(len(rows) + 1), str(lo), str(hi), str(mid), str(a[mid])]
        if a[mid] == target:
            rows.append(row + [f"equal: found at index {mid}"])
            return headers, rows, mid
        if a[mid] < target:
            rows.append(row + [f"{a[mid]} < {target}: lo = {mid + 1}"])
            lo = mid + 1
        else:
            rows.append(row + [f"{a[mid]} > {target}: hi = {mid - 1}"])
            hi = mid - 1
    rows.append(["end", str(lo), str(hi), "-", "-", "lo > hi: not found"])
    return headers, rows, -1


def pair_with_sum(a, target):
    """Two pointers on a sorted list. Returns (i, j) with a[i] + a[j] == target, or None."""
    left, right = 0, len(a) - 1
    while left < right:
        s = a[left] + a[right]
        if s == target:
            return left, right
        if s < target:
            left += 1          # need a bigger sum
        else:
            right -= 1         # need a smaller sum
    return None


def trace_pair_with_sum(a, target):
    headers = ["Step", "left", "right", "a[left] + a[right]", "Move"]
    rows = []
    left, right = 0, len(a) - 1
    while left < right:
        s = a[left] + a[right]
        if s == target:
            rows.append([str(len(rows) + 1), str(left), str(right), f"{a[left]} + {a[right]} = {s}", "match, stop"])
            return headers, rows, (left, right)
        move = f"{s} < {target}: left++" if s < target else f"{s} > {target}: right--"
        rows.append([str(len(rows) + 1), str(left), str(right), f"{a[left]} + {a[right]} = {s}", move])
        if s < target:
            left += 1
        else:
            right -= 1
    return headers, rows, None


def longest_unique_substring(s):
    """Sliding window: length of the longest substring without repeated characters."""
    last_seen = {}
    left = best = 0
    for right, ch in enumerate(s):
        if ch in last_seen and last_seen[ch] >= left:
            left = last_seen[ch] + 1     # jump past the previous copy
        last_seen[ch] = right
        best = max(best, right - left + 1)
    return best


def trace_longest_unique_substring(s):
    headers = ["right", "char", "Repeat inside window?", "left", "Window", "best"]
    rows = []
    last_seen = {}
    left = best = 0
    for right, ch in enumerate(s):
        if ch in last_seen and last_seen[ch] >= left:
            note = f"yes (at {last_seen[ch]}), left -> {last_seen[ch] + 1}"
            left = last_seen[ch] + 1
        else:
            note = "no"
        last_seen[ch] = right
        best = max(best, right - left + 1)
        rows.append([str(right), ch, note, str(left), f"`{s[left:right + 1]}`", str(best)])
    return headers, rows, best


def factorial(n):
    if n <= 1:           # base case stops the recursion
        return 1
    return n * factorial(n - 1)


def trace_factorial(n):
    headers = ["Step", "Event", "Call stack (top at right)", "Value"]
    rows = []
    stack = []

    def go(k):
        stack.append(f"f({k})")
        rows.append([str(len(rows) + 1), f"call factorial({k})", " ".join(stack), "-"])
        if k <= 1:
            result = 1
            note = "base case"
        else:
            sub = go(k - 1)
            result = k * sub
            note = f"{k} * {sub}"
        stack.pop()
        rows.append([str(len(rows) + 1), f"return from factorial({k})", " ".join(stack) or "(empty)",
                     f"{note} = {result}" if k > 1 else f"1 ({note})"])
        return result

    value = go(n)
    return headers, rows, value


def subsets(nums):
    result, path = [], []

    def backtrack(start):
        result.append(path.copy())          # every node of the tree is a subset
        for i in range(start, len(nums)):
            path.append(nums[i])            # choose
            backtrack(i + 1)                # explore
            path.pop()                      # un-choose

    backtrack(0)
    return result


def trace_subsets(nums):
    headers = ["Step", "Event", "path", "Subsets recorded"]
    rows = []
    result, path = [], []

    def backtrack(start):
        result.append(path.copy())
        rows.append([str(len(rows) + 1), f"record {fmt(path)}", fmt(path), str(len(result))])
        for i in range(start, len(nums)):
            path.append(nums[i])
            rows.append([str(len(rows) + 1), f"choose {nums[i]}", fmt(path), str(len(result))])
            backtrack(i + 1)
            path.pop()
            rows.append([str(len(rows) + 1), f"undo {nums[i]}", fmt(path), str(len(result))])

    backtrack(0)
    return headers, rows, result


def coin_change(coins, amount):
    """Fewest coins that sum to amount, or -1 if impossible."""
    INF = float("inf")
    dp = [0] + [INF] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and dp[a - c] + 1 < dp[a]:
                dp[a] = dp[a - c] + 1
    return dp[amount] if dp[amount] != INF else -1


def trace_coin_change(coins, amount):
    INF = float("inf")
    dp = [0] + [INF] * amount
    choice = [None] * (amount + 1)
    headers = ["amount a", "Candidates dp[a - c] + 1", "dp[a]", "Last coin used"]
    rows = [["0", "base case", "0", "-"]]
    for a in range(1, amount + 1):
        cands = []
        for c in coins:
            if c <= a:
                val = dp[a - c] + 1
                cands.append(f"c={c}: dp[{a - c}]+1={'inf' if val == INF else val}")
                if val < dp[a]:
                    dp[a] = val
                    choice[a] = c
        rows.append([str(a), "; ".join(cands), "inf" if dp[a] == INF else str(dp[a]),
                     str(choice[a]) if choice[a] else "-"])
    coins_used = []
    a = amount
    while a > 0 and choice[a]:
        coins_used.append(choice[a])
        a -= choice[a]
    return headers, rows, (dp[amount] if dp[amount] != INF else -1), coins_used


def lcs(x, y):
    """Length of the longest common subsequence of x and y."""
    m, n = len(x), len(y)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if x[i - 1] == y[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[m][n]


def lcs_table(x, y):
    m, n = len(x), len(y)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if x[i - 1] == y[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    # walk back to recover one LCS string
    i, j, out = m, n, []
    while i and j:
        if x[i - 1] == y[j - 1]:
            out.append(x[i - 1])
            i, j = i - 1, j - 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1
    headers = ["", "(empty)"] + list(y)
    rows = []
    for i in range(m + 1):
        label = "(empty)" if i == 0 else x[i - 1]
        rows.append([label] + [str(v) for v in dp[i]])
    return headers, rows, dp[m][n], "".join(reversed(out))
