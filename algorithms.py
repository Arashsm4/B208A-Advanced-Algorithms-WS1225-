import heapq
import math
import time
import tracemalloc
from typing import Dict, List, Optional, Tuple

from graph import Graph


def _haversine_minutes(graph: Graph, node_a: str, node_b: str) -> float:
    na, nb = graph.nodes[node_a], graph.nodes[node_b]
    R = 6371.0
    lat1, lon1 = math.radians(na.lat), math.radians(na.lon)
    lat2, lon2 = math.radians(nb.lat), math.radians(nb.lon)
    a = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * R * math.asin(math.sqrt(a)) / (40.0 / 60.0)


def _reconstruct(prev: Dict[str, Optional[str]], start: str, end: str) -> List[str]:
    path, cur = [], end
    while cur is not None:
        path.append(cur)
        cur = prev.get(cur)
    path.reverse()
    return path if (path and path[0] == start) else []


def _result(cost, path, explored, runtime_ms, memory_kb):
    return {
        "cost": cost,
        "path": path,
        "explored": explored,
        "runtime_ms": round(runtime_ms, 4),
        "memory_kb": round(memory_kb, 4),
    }


def dijkstra(graph: Graph, start: str, end: str) -> dict:
    if start not in graph.nodes:
        raise KeyError(f"Node not found: {start!r}")
    if end not in graph.nodes:
        raise KeyError(f"Node not found: {end!r}")

    tracemalloc.start()
    t0 = time.perf_counter()

    INF = math.inf
    dist = {n: INF for n in graph.nodes}
    prev = {n: None for n in graph.nodes}
    dist[start] = 0.0
    heap = [(0.0, start)]
    visited = set()
    explored = []

    while heap:
        d, u = heapq.heappop(heap)
        if u in visited:
            continue
        visited.add(u)
        explored.append(u)
        if u == end:
            break
        for edge in graph.get_neighbors(u):
            nd = d + edge.weight
            if nd < dist[edge.destination]:
                dist[edge.destination] = nd
                prev[edge.destination] = u
                heapq.heappush(heap, (nd, edge.destination))

    t1 = time.perf_counter()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    cost = dist[end] if dist[end] != INF else INF
    return _result(cost, _reconstruct(prev, start, end),
                   explored, (t1 - t0) * 1000, peak / 1024)


def astar(graph: Graph, start: str, end: str) -> dict:
    if start not in graph.nodes:
        raise KeyError(f"Node not found: {start!r}")
    if end not in graph.nodes:
        raise KeyError(f"Node not found: {end!r}")

    tracemalloc.start()
    t0 = time.perf_counter()

    INF = math.inf
    g_score = {n: INF for n in graph.nodes}
    prev = {n: None for n in graph.nodes}
    g_score[start] = 0.0
    heap = [(_haversine_minutes(graph, start, end), 0.0, start)]
    closed = set()
    explored = []

    while heap:
        _, g, u = heapq.heappop(heap)
        if u in closed:
            continue
        closed.add(u)
        explored.append(u)
        if u == end:
            break
        for edge in graph.get_neighbors(u):
            ng = g + edge.weight
            if ng < g_score[edge.destination]:
                g_score[edge.destination] = ng
                prev[edge.destination] = u
                h = _haversine_minutes(graph, edge.destination, end)
                heapq.heappush(heap, (ng + h, ng, edge.destination))

    t1 = time.perf_counter()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    cost = g_score[end] if g_score[end] != INF else INF
    return _result(cost, _reconstruct(prev, start, end),
                   explored, (t1 - t0) * 1000, peak / 1024)


def find_nearest_hospital(graph: Graph, start: str) -> dict:
    hospitals = graph.hospital_nodes()
    if not hospitals:
        raise ValueError("No hospital nodes in graph.")
    best = None
    for h in hospitals:
        r = dijkstra(graph, start, h)
        if best is None or r["cost"] < best["cost"]:
            best = {**r, "hospital": h}
    return best


def benchmark(graph: Graph, start: str, end: str, runs: int = 500) -> Tuple[dict, dict]:
    d_result = dijkstra(graph, start, end)
    a_result = astar(graph, start, end)
    d_times, a_times = [], []
    for _ in range(runs):
        t = time.perf_counter()
        dijkstra(graph, start, end)
        d_times.append((time.perf_counter() - t) * 1000)
        t = time.perf_counter()
        astar(graph, start, end)
        a_times.append((time.perf_counter() - t) * 1000)
    d_result["runtime_ms"] = round(sum(d_times) / runs, 6)
    a_result["runtime_ms"] = round(sum(a_times) / runs, 6)
    return d_result, a_result
