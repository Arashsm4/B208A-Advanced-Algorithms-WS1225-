import sys
import os
import math

from graph import build_berlin_graph
from algorithms import dijkstra, astar, find_nearest_hospital, benchmark
from visualization import (
    generate_graph_diagram,
    generate_comparison_chart,
    generate_runtime_memory_chart,
    generate_hospital_routes_chart,
    generate_leaflet_map,
)

SCENARIOS = [
    ("Home -> Hospital",      "Theodor-Heuss-Platz", "Charité Mitte",   22),
    ("NachBar -> Work",       "Nollendorfplatz",     "Siemens Berlin",  19),
    ("University -> Friends", "GISMA Berlin",        "Tempelhof",       12),
    ("Home -> University",    "Theodor-Heuss-Platz", "GISMA Berlin",    16),
    ("Work -> NachBar",       "Siemens Berlin",      "Nollendorfplatz", 19),
]

W   = 72
SEP = "=" * W
DIV = "-" * W


def fmt_path(path):
    return " -> ".join(path)


def main():
    print()
    print(SEP)
    print("       BERLIN TRANSIT PATHFINDING SYSTEM")
    print("       Dijkstra & A*  |  Python Implementation")
    print(SEP)

    graph = build_berlin_graph()
    print()
    graph.print_summary()

    print()
    print(SEP)
    print("  EMPIRICAL EVALUATION  (500-run average)")
    print(SEP)
    print()
    print(f"  {'#':<3} {'Scenario':<26} {'Alg':<10} {'Min':>5} "
          f"{'Nodes':>6} {'ms':>12} {'KB':>10}  OK?")
    print("  " + DIV)

    results = []
    map_scenarios = []
    all_pass = True

    for i, (label, start, end, expected) in enumerate(SCENARIOS, 1):
        d, a = benchmark(graph, start, end, runs=500)

        d_ok  = (d["cost"] == expected)
        a_ok  = (a["cost"] == expected)
        agree = (d["cost"] == a["cost"] and d["path"] == a["path"])
        if not d_ok or not a_ok or not agree:
            all_pass = False

        print(f"  S{i}  {label:<26} {'Dijkstra':<10} {d['cost']:>5.0f} "
              f"{len(d['explored']):>6} {d['runtime_ms']:>12.6f} {d['memory_kb']:>10.4f}  {'v' if d_ok else 'X'}")
        print(f"  {'':3} {'':<26} {'A*':<10} {a['cost']:>5.0f} "
              f"{len(a['explored']):>6} {a['runtime_ms']:>12.6f} {a['memory_kb']:>10.4f}  {'v' if a_ok else 'X'}")
        print()
        print(f"     Dijkstra : {fmt_path(d['path'])}")
        print(f"     A*       : {fmt_path(a['path'])}")
        print(f"     Match    : {'PASS' if agree else 'FAIL'}  "
              f"| A* saved {len(d['explored']) - len(a['explored'])} node(s)")
        print()

        results.append({
            "name": label,
            "dijkstra": {
                "cost": d["cost"], "nodes_explored": len(d["explored"]),
                "runtime_ms": d["runtime_ms"], "memory_kb": d["memory_kb"],
            },
            "astar": {
                "cost": a["cost"], "nodes_explored": len(a["explored"]),
                "runtime_ms": a["runtime_ms"], "memory_kb": a["memory_kb"],
            },
        })
        map_scenarios.append({"name": label, "path": d["path"], "cost": d["cost"]})

    print("  " + DIV)
    print(f"  Result: {'ALL PASS' if all_pass else 'SOME FAILED'}")

    n = graph.node_count()
    m = graph.edge_count()
    td = sum(r["dijkstra"]["nodes_explored"] for r in results)
    ta = sum(r["astar"]["nodes_explored"]    for r in results)

    print()
    print(SEP)
    print("  COMPLEXITY ANALYSIS")
    print(SEP)
    print()
    print(f"  n = {n} nodes,  m = {m} edges")
    print(f"  Time  complexity: O(m log n) = O({m} x log {n}) = O({m} x {math.log2(n):.2f}) ~ O({int(m * math.log2(n))})")
    print(f"  Space complexity: O(n + m)   = O({n} + {m}) = O({n + m})")
    print()
    print(f"  Total node expansions across 5 scenarios:")
    print(f"    Dijkstra : {td}")
    print(f"    A*       : {ta}  ({td - ta} fewer)")
    print(f"  Both algorithms found identical optimal paths: {'YES' if all_pass else 'NO'}")

    print()
    print(SEP)
    print("  NEAREST HOSPITAL — ALL NODES TO CHARITE MITTE")
    print(SEP)
    print()
    print(f"  {'Start':<28} {'Hospital':<20} {'Min':>5}  Path")
    print("  " + DIV)

    hospital_data = []
    for name, node in graph.nodes.items():
        if node.is_hospital:
            continue
        r = find_nearest_hospital(graph, name)
        print(f"  {name:<28} {r['hospital']:<20} {r['cost']:>5.0f}  {fmt_path(r['path'])}")
        hospital_data.append({
            "start": name, "cost": r["cost"],
            "path": r["path"], "hops": len(r["path"]),
            "color": node.color,
        })

    print()
    print(SEP)
    print("  GENERATING OUTPUT FILES")
    print(SEP)
    print()

    tasks = [
        ("Graph diagram",        generate_graph_diagram,        (graph,)),
        ("Algorithm comparison", generate_comparison_chart,     (results,)),
        ("Runtime & memory",     generate_runtime_memory_chart, (results,)),
        ("Hospital routes",      generate_hospital_routes_chart,(hospital_data,)),
        ("Interactive map",      generate_leaflet_map,          (graph, map_scenarios)),
    ]

    generated = []
    for desc, fn, args in tasks:
        try:
            path = fn(*args)
            size = os.path.getsize(path)
            print(f"  [OK]  {desc:<26} ->  {path}  ({size:,} bytes)")
            generated.append(path)
        except Exception as exc:
            print(f"  [FAIL] {desc}: {exc}", file=sys.stderr)

    print()
    print(SEP)
    print(f"  Done. {len(generated)}/5 files in output/")
    print()
    print("  Interactive map: open output/berlin_map.html in any web browser.")
    print("  Requires internet connection to load the Leaflet map library.")
    print(SEP)
    print()


if __name__ == "__main__":
    main()
