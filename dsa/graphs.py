"""Graph algorithms: BFS, DFS, Dijkstra and topological sort, with traces."""

import heapq
from collections import deque

from .structures import fmt


def bfs(graph, start):
    """Return (visit order, distance in edges) from start."""
    dist = {start: 0}
    order = []
    queue = deque([start])
    while queue:
        node = queue.popleft()
        order.append(node)
        for nb in graph[node]:
            if nb not in dist:          # mark when enqueued, not when visited
                dist[nb] = dist[node] + 1
                queue.append(nb)
    return order, dist


def trace_bfs(graph, start):
    headers = ["Step", "Dequeue", "Newly discovered (distance)", "Queue after", "Visit order"]
    rows = []
    dist = {start: 0}
    order = []
    queue = deque([start])
    step = 0
    while queue:
        node = queue.popleft()
        order.append(node)
        found = []
        for nb in graph[node]:
            if nb not in dist:
                dist[nb] = dist[node] + 1
                queue.append(nb)
                found.append(f"{nb} ({dist[nb]})")
        step += 1
        rows.append([str(step), node, ", ".join(found) or "none", fmt(list(queue)), fmt(order)])
    return headers, rows, order, dist


def dfs(graph, start):
    order = []
    seen = set()

    def visit(node):
        seen.add(node)
        order.append(node)
        for nb in graph[node]:
            if nb not in seen:
                visit(nb)

    visit(start)
    return order


def trace_dfs(graph, start):
    headers = ["Step", "Event", "Call stack (path)", "Visit order"]
    rows = []
    order, seen, path = [], set(), []

    def visit(node):
        seen.add(node)
        order.append(node)
        path.append(node)
        rows.append([str(len(rows) + 1), f"enter {node}", " -> ".join(path), fmt(order)])
        for nb in graph[node]:
            if nb not in seen:
                visit(nb)
        path.pop()
        rows.append([str(len(rows) + 1), f"leave {node}", " -> ".join(path) or "(empty)", fmt(order)])

    visit(start)
    return headers, rows, order


def dijkstra(graph, source):
    """graph: {node: [(neighbor, weight), ...]} with non-negative weights."""
    dist = {source: 0}
    heap = [(0, source)]
    while heap:
        d, node = heapq.heappop(heap)
        if d > dist[node]:
            continue                      # stale entry, a shorter path was found
        for nb, w in graph[node]:
            nd = d + w
            if nd < dist.get(nb, float("inf")):
                dist[nb] = nd
                heapq.heappush(heap, (nd, nb))
    return dist


def trace_dijkstra(graph, source, nodes):
    headers = ["Step", "Pop (dist, node)", "Relaxations"] + [f"dist {n}" for n in nodes] + ["Heap after"]
    rows = []
    dist = {source: 0}
    heap = [(0, source)]
    step = 0
    while heap:
        d, node = heapq.heappop(heap)
        step += 1
        if d > dist[node]:
            relax = f"stale (best is {dist[node]}), skip"
        else:
            parts = []
            for nb, w in graph[node]:
                nd = d + w
                old = dist.get(nb, float("inf"))
                if nd < old:
                    dist[nb] = nd
                    heapq.heappush(heap, (nd, nb))
                    parts.append(f"{nb}: {'inf' if old == float('inf') else old} -> {nd}")
                else:
                    parts.append(f"{nb}: keep {old}")
            relax = "; ".join(parts) or "no edges"
        dist_cells = [str(dist[n]) if n in dist else "inf" for n in nodes]
        heap_txt = ", ".join(f"({x}, {y})" for x, y in sorted(heap)) or "empty"
        rows.append([str(step), f"({d}, {node})", relax] + dist_cells + [heap_txt])
    return headers, rows, dist


def topological_sort(graph):
    """Kahn's algorithm. graph: {node: [nodes that depend on it]}.
    Returns an order, or raises ValueError if there is a cycle."""
    indegree = {n: 0 for n in graph}
    for n in graph:
        for m in graph[n]:
            indegree[m] += 1
    queue = deque(n for n in graph if indegree[n] == 0)
    order = []
    while queue:
        n = queue.popleft()
        order.append(n)
        for m in graph[n]:
            indegree[m] -= 1
            if indegree[m] == 0:
                queue.append(m)
    if len(order) != len(graph):
        raise ValueError("graph has a cycle")
    return order


def trace_topological_sort(graph):
    indegree = {n: 0 for n in graph}
    for n in graph:
        for m in graph[n]:
            indegree[m] += 1
    headers = ["Step", "Take", "Indegree updates", "Queue after", "Order so far"]
    queue = deque(n for n in graph if indegree[n] == 0)
    rows = [["start", "-", "indegrees: " + ", ".join(f"{n}={indegree[n]}" for n in graph),
             fmt(list(queue)), "[]"]]
    order = []
    step = 0
    while queue:
        n = queue.popleft()
        order.append(n)
        ups = []
        for m in graph[n]:
            indegree[m] -= 1
            ups.append(f"{m}: {indegree[m] + 1} -> {indegree[m]}" + (" (ready)" if indegree[m] == 0 else ""))
            if indegree[m] == 0:
                queue.append(m)
        step += 1
        rows.append([str(step), n, "; ".join(ups) or "none", fmt(list(queue)), fmt(order)])
    return headers, rows, order
