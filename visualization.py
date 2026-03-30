import os
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
import networkx as nx
from typing import Dict, List

from graph import Graph

# I love the plot thingy I used to make 3d stuff in mathlab with it so it was kinda known what should I know but again I used some online repo and resources to make sure I don't mess it up 

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

BG     = "#1a1a2e"
PANEL  = "#16213e"
BLUE   = "#3b82f6"
RED    = "#ef4444"
GREEN  = "#22c55e"
TEXT   = "#e2e8f0"
MUTED  = "#94a3b8"
GRID   = "#1e3a5f"
BORDER = "#334155"


def _style_ax(ax):
    ax.set_facecolor(PANEL)
    ax.tick_params(colors=TEXT, labelsize=9)
    ax.yaxis.label.set_color(TEXT)
    ax.xaxis.label.set_color(TEXT)
    ax.title.set_color(TEXT)
    for sp in ax.spines.values():
        sp.set_edgecolor(BORDER)
    ax.grid(axis="y", color=GRID, linewidth=0.8, alpha=0.8)
    ax.set_axisbelow(True)


def _bar_labels(ax, bars, fmt="{:.0f}"):
    for b in bars:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 0.05,
                fmt.format(h), ha="center", va="bottom",
                fontsize=9, color=TEXT, fontweight="bold")


def generate_graph_diagram(graph: Graph) -> str:
    G = nx.Graph()
    pos: Dict[str, tuple] = {}
    drawn = set()

    for name, node in graph.nodes.items():
        G.add_node(name)
        pos[name] = (node.lon, node.lat)

    for name, edges in graph.adjacency.items():
        for edge in edges:
            key = tuple(sorted([name, edge.destination]))
            if key not in drawn:
                drawn.add(key)
                G.add_edge(name, edge.destination, weight=edge.weight, line=edge.line)

    fig, ax = plt.subplots(figsize=(16, 10))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.grid(True, color=GRID, linewidth=0.5, alpha=0.5)

    node_colors = [graph.nodes[n].color for n in G.nodes()]

    nx.draw_networkx_edges(G, pos, ax=ax,
        edge_color="#4a6fa5", width=2.5, alpha=0.75, style="dashed")

    nx.draw_networkx_edge_labels(G, pos,
        edge_labels={(u, v): f"{G[u][v]['weight']}m" for u, v in G.edges()},
        ax=ax, font_size=8.5, font_color=MUTED,
        bbox=dict(boxstyle="round,pad=0.3", fc=PANEL, ec=BORDER, alpha=0.9))

    nx.draw_networkx_nodes(G, pos, ax=ax,
        node_color=node_colors, node_size=2600,
        linewidths=2.5, edgecolors="white", alpha=0.95)

    labels = {}
    short_names = {
        "Theodor-Heuss-Platz": "Th-Heuss-Pl.",
        "Charité Mitte":       "Charite\nMitte",
        "Siemens Berlin":      "Siemens\nBerlin",
        "GISMA Berlin":        "GISMA\nBerlin",
        "Nollendorfplatz":     "Nollendorf-\nplatz",
        "Tempelhof":           "Tempelhof",
    }
    for n in G.nodes():
        nd = graph.nodes[n]
        labels[n] = f"[{nd.label}]\n{short_names.get(n, n)}"

    nx.draw_networkx_labels(G, pos, labels=labels, ax=ax,
        font_size=6.5, font_color="white", font_weight="bold")

    ax.set_title(
        "Berlin Transit Network — Weighted Graph\n"
        "Nodes = locations  |  Edges = transit connections  |  Labels = travel time (min)",
        fontsize=12, fontweight="bold", color=TEXT, pad=14)
    ax.set_xlabel("Longitude (E)", fontsize=9, color=MUTED)
    ax.set_ylabel("Latitude (N)",  fontsize=9, color=MUTED)
    ax.tick_params(colors=MUTED)
    for sp in ax.spines.values():
        sp.set_edgecolor(BORDER)

    role_colors = [
        ("Home", "#e74c3c"), ("University", "#3498db"),
        ("Hospital", "#2ecc71"), ("Work", "#f39c12"),
        ("NachBar", "#9b59b6"), ("Friends", "#e91e63"),
    ]
    patches = [mpatches.Patch(facecolor=c, edgecolor="white", label=r)
               for r, c in role_colors]
    legend = ax.legend(handles=patches, loc="lower right", fontsize=9,
                       framealpha=0.9, title="Location Type",
                       facecolor=PANEL, edgecolor=BORDER, labelcolor=TEXT)
    legend.get_title().set_color("#7dd3fc")
    legend.get_title().set_fontsize(9)

    fig.text(0.5, 0.01,
             "Node positions based on real WGS-84 geographic coordinates  |  Source: BVG route data, Berlin.de",
             ha="center", fontsize=8, color=MUTED)

    plt.tight_layout(rect=[0, 0.03, 1, 1])
    out = os.path.join(OUTPUT_DIR, "graph_diagram.png")
    plt.savefig(out, dpi=160, bbox_inches="tight", facecolor=BG)
    plt.close()
    return out


def generate_comparison_chart(results: List[Dict]) -> str:
    labels = [f"S{i+1}" for i in range(len(results))]
    d_exp  = [r["dijkstra"]["nodes_explored"] for r in results]
    a_exp  = [r["astar"]["nodes_explored"]    for r in results]
    d_time = [r["dijkstra"]["cost"]           for r in results]
    a_time = [r["astar"]["cost"]              for r in results]
    x, w = list(range(len(labels))), 0.35

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
    fig.patch.set_facecolor(BG)
    fig.suptitle("Dijkstra vs A*  —  Algorithm Comparison",
                 fontsize=15, fontweight="bold", color=TEXT, y=1.02)

    _style_ax(ax1)
    b1 = ax1.bar([i - w/2 for i in x], d_exp, w, label="Dijkstra", color=BLUE, alpha=0.9, zorder=3)
    b2 = ax1.bar([i + w/2 for i in x], a_exp, w, label="A*",       color=RED,  alpha=0.9, zorder=3)
    _bar_labels(ax1, b1)
    _bar_labels(ax1, b2)
    ax1.set_title("Nodes Explored per Scenario", fontsize=12, fontweight="bold", pad=10)
    ax1.set_xlabel("Scenario", fontsize=10)
    ax1.set_ylabel("Number of Nodes Explored", fontsize=10)
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=11, color=TEXT)
    ax1.legend(fontsize=10, facecolor="#0f3460", edgecolor=BORDER, labelcolor=TEXT)
    td, ta = sum(d_exp), sum(a_exp)
    ax1.text(0.02, 0.97, f"Total: Dijkstra={td}, A*={ta}\nA* saved {td-ta} expansion(s)",
             transform=ax1.transAxes, fontsize=8.5, color=GREEN, va="top",
             bbox=dict(boxstyle="round,pad=0.4", fc=PANEL, ec=BORDER, alpha=0.9))

    _style_ax(ax2)
    b3 = ax2.bar([i - w/2 for i in x], d_time, w, label="Dijkstra", color=BLUE, alpha=0.9, zorder=3)
    b4 = ax2.bar([i + w/2 for i in x], a_time, w, label="A*",       color=RED,  alpha=0.9, zorder=3)
    _bar_labels(ax2, b3)
    _bar_labels(ax2, b4)
    agree = all(r["dijkstra"]["cost"] == r["astar"]["cost"] for r in results)
    ax2.set_title("Shortest Path Travel Time (min)\n[Equal values confirm both algorithms are correct]",
                  fontsize=11, fontweight="bold", pad=10)
    ax2.set_xlabel("Scenario", fontsize=10)
    ax2.set_ylabel("Travel Time (minutes)", fontsize=10)
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=11, color=TEXT)
    ax2.legend(fontsize=10, facecolor="#0f3460", edgecolor=BORDER, labelcolor=TEXT)
    ax2.text(0.02, 0.97,
             "Agreement: PASS" if agree else "Agreement: FAIL",
             transform=ax2.transAxes, fontsize=9,
             color=GREEN if agree else RED, va="top",
             bbox=dict(boxstyle="round,pad=0.4", fc=PANEL, ec=BORDER, alpha=0.9))

    fig.text(0.5, -0.02,
             "   |   ".join(f"S{i+1}: {r['name']}" for i, r in enumerate(results)),
             ha="center", fontsize=8, color=MUTED)

    plt.tight_layout()
    out = os.path.join(OUTPUT_DIR, "comparison_chart.png")
    plt.savefig(out, dpi=160, bbox_inches="tight", facecolor=BG)
    plt.close()
    return out


def generate_runtime_memory_chart(results: List[Dict]) -> str:
    labels = [f"S{i+1}" for i in range(len(results))]
    d_rt  = [r["dijkstra"]["runtime_ms"] for r in results]
    a_rt  = [r["astar"]["runtime_ms"]    for r in results]
    d_mem = [r["dijkstra"]["memory_kb"]  for r in results]
    a_mem = [r["astar"]["memory_kb"]     for r in results]
    x, w = list(range(len(labels))), 0.35

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
    fig.patch.set_facecolor(BG)
    fig.suptitle("Empirical Performance — Runtime & Memory Usage\n(averaged over 500 runs)",
                 fontsize=13, fontweight="bold", color=TEXT, y=1.03)

    _style_ax(ax1)
    b1 = ax1.bar([i - w/2 for i in x], d_rt, w, label="Dijkstra", color=BLUE, alpha=0.9, zorder=3)
    b2 = ax1.bar([i + w/2 for i in x], a_rt, w, label="A*",       color=RED,  alpha=0.9, zorder=3)
    _bar_labels(ax1, b1, fmt="{:.4f}")
    _bar_labels(ax1, b2, fmt="{:.4f}")
    ax1.set_title("Average Runtime per Query (ms)", fontsize=12, fontweight="bold", pad=10)
    ax1.set_xlabel("Scenario", fontsize=10)
    ax1.set_ylabel("Runtime (ms)", fontsize=10)
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=11, color=TEXT)
    ax1.legend(fontsize=10, facecolor="#0f3460", edgecolor=BORDER, labelcolor=TEXT)

    _style_ax(ax2)
    b3 = ax2.bar([i - w/2 for i in x], d_mem, w, label="Dijkstra", color=BLUE, alpha=0.9, zorder=3)
    b4 = ax2.bar([i + w/2 for i in x], a_mem, w, label="A*",       color=RED,  alpha=0.9, zorder=3)
    _bar_labels(ax2, b3, fmt="{:.2f}")
    _bar_labels(ax2, b4, fmt="{:.2f}")
    ax2.set_title("Peak Memory Usage (KB)\n[Measured via tracemalloc]",
                  fontsize=11, fontweight="bold", pad=10)
    ax2.set_xlabel("Scenario", fontsize=10)
    ax2.set_ylabel("Memory (KB)", fontsize=10)
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=11, color=TEXT)
    ax2.legend(fontsize=10, facecolor="#0f3460", edgecolor=BORDER, labelcolor=TEXT)

    fig.text(0.5, -0.02,
             "   |   ".join(f"S{i+1}: {r['name']}" for i, r in enumerate(results)),
             ha="center", fontsize=8, color=MUTED)

    plt.tight_layout()
    out = os.path.join(OUTPUT_DIR, "runtime_memory.png")
    plt.savefig(out, dpi=160, bbox_inches="tight", facecolor=BG)
    plt.close()
    return out


def generate_hospital_routes_chart(hospital_results: List[Dict]) -> str:
    names  = [r["start"] for r in hospital_results]
    costs  = [r["cost"]  for r in hospital_results]
    hops   = [r["hops"]  for r in hospital_results]
    colors = [r["color"] for r in hospital_results]

    fig = plt.figure(figsize=(16, 9))
    fig.patch.set_facecolor(BG)
    gs = gridspec.GridSpec(2, 2, figure=fig,
                           height_ratios=[4, 1], wspace=0.35, hspace=0.55)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    axt = fig.add_subplot(gs[1, :])

    fig.suptitle("Nearest Hospital Routes — All Nodes to Charite Mitte\n"
                 "Emergency Service Pathfinding",
                 fontsize=13, fontweight="bold", color=TEXT, y=1.01)

    _style_ax(ax1)
    bars = ax1.barh(names, costs, color=colors, alpha=0.9, zorder=3, height=0.55)
    for bar, val in zip(bars, costs):
        ax1.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2,
                 f"{val:.0f} min", va="center", ha="left",
                 fontsize=10, color=TEXT, fontweight="bold")
    ax1.set_title("Travel Time to Charite Mitte (minutes)",
                  fontsize=11, fontweight="bold", pad=10)
    ax1.set_xlabel("Minutes", fontsize=10)
    ax1.tick_params(axis="y", colors=TEXT, labelsize=8.5)
    ax1.grid(axis="x", color=GRID, linewidth=0.8, alpha=0.8)
    ax1.invert_yaxis()

    _style_ax(ax2)
    bars2 = ax2.barh(names, hops, color=colors, alpha=0.9, zorder=3, height=0.55)
    for bar, val in zip(bars2, hops):
        ax2.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height() / 2,
                 str(val), va="center", ha="left",
                 fontsize=12, color=TEXT, fontweight="bold")
    ax2.set_title("Number of Stops Along the Path",
                  fontsize=11, fontweight="bold", pad=10)
    ax2.set_xlabel("Stops", fontsize=10)
    ax2.set_xticks(range(0, max(hops) + 2))
    ax2.tick_params(axis="y", colors=TEXT, labelsize=8.5)
    ax2.grid(axis="x", color=GRID, linewidth=0.8, alpha=0.8)
    ax2.invert_yaxis()

    axt.set_facecolor(PANEL)
    axt.set_axis_off()
    axt.set_title("Full Routes", fontsize=10, fontweight="bold",
                  color="#7dd3fc", pad=6, loc="left")

    table_data = [[r["start"], " -> ".join(r["path"]), f"{r['cost']:.0f}"]
                  for r in hospital_results]
    tbl = axt.table(cellText=table_data,
                    colLabels=["Start Node", "Path", "Time (min)"],
                    cellLoc="left", loc="center",
                    bbox=[0, -0.1, 1, 1.1])
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(8.5)
    for (row, col), cell in tbl.get_celld().items():
        cell.set_facecolor("#0f3460" if row == 0 else PANEL)
        cell.set_edgecolor(BORDER)
        cell.set_text_props(color=TEXT if row > 0 else "#7dd3fc",
                            fontweight="bold" if row == 0 else "normal")

    out = os.path.join(OUTPUT_DIR, "hospital_routes.png")
    plt.savefig(out, dpi=160, bbox_inches="tight", facecolor=BG)
    plt.close()
    return out


#honestly I wanted to use more offline like map and make it manual but I find this easier and more practical. there are some pretty stuff that should have been in other way but this is best I can get in shortest amount of time for the project although it is not perfect but it was kinda fun reminded me of old times

MAP_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>Berlin Transit Pathfinding</title>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: 'Segoe UI', Arial, sans-serif; background: #1a1a2e; color: #eee;
           height: 100vh; display: flex; flex-direction: column; }
    #header { background: linear-gradient(135deg, #16213e, #0f3460); padding: 14px 22px;
              display: flex; align-items: center; gap: 14px;
              box-shadow: 0 2px 10px rgba(0,0,0,.5); z-index: 999; flex-shrink: 0; }
    #header h1 { font-size: 1.15rem; font-weight: 700; color: #e2e8f0; }
    #header p  { font-size: 0.76rem; color: #94a3b8; margin-top: 2px; }
    .badge { background: #0f3460; border: 1px solid #334155; border-radius: 20px;
             padding: 3px 12px; font-size: 0.72rem; color: #7dd3fc; white-space: nowrap; }
    #main { display: flex; flex: 1; overflow: hidden; }
    #map  { flex: 1; min-width: 0; }
    #sidebar { width: 320px; min-width: 320px; background: #16213e; overflow-y: auto;
               padding: 14px; border-left: 1px solid #334155;
               display: flex; flex-direction: column; gap: 10px; }
    .panel { background: #0f3460; border-radius: 10px; padding: 12px; border: 1px solid #1e3a5f; }
    .panel h3 { font-size: 0.74rem; font-weight: 700; text-transform: uppercase;
                letter-spacing: .08em; color: #7dd3fc; margin-bottom: 8px; }
    .node-row { display: flex; align-items: center; gap: 8px; margin: 4px 0; font-size: 0.81rem; }
    .dot { width: 11px; height: 11px; border-radius: 50%; flex-shrink: 0; }
    .sc-card { border-radius: 8px; padding: 9px 11px; margin: 4px 0;
               background: #1a2a4a; border-left: 4px solid #ccc;
               cursor: pointer; transition: background .15s; }
    .sc-card:hover { background: #253a5e; }
    .sc-title { font-size: 0.82rem; font-weight: 600; }
    .sc-path  { font-size: 0.71rem; color: #94a3b8; margin-top: 3px; word-break: break-word; }
    .sc-info  { font-size: 0.74rem; color: #4ade80; margin-top: 4px; font-weight: 600; }
    .btn { background: #1e3a5f; border: 1px solid #334155; border-radius: 6px;
           color: #e2e8f0; padding: 6px 10px; font-size: 0.76rem;
           cursor: pointer; transition: background .15s; width: 100%; margin-top: 5px; }
    .btn:hover { background: #253a5e; }
    .btn.on { background: #0ea5e9; border-color: #0ea5e9; color: #fff; }
    ::-webkit-scrollbar { width: 5px; }
    ::-webkit-scrollbar-track { background: #0f3460; }
    ::-webkit-scrollbar-thumb { background: #334155; border-radius: 4px; }
  </style>
</head>
<body>
<div id="header">
  <div>
    <h1>&#x1F687; Berlin Transit Pathfinding</h1>
    <p>Dijkstra &amp; A* Route Explorer &nbsp;|&nbsp; Edge weights = travel time (min)</p>
  </div>
  <span class="badge">6 Nodes &bull; 9 Edges</span>
</div>
<div id="main">
  <div id="map"></div>
  <div id="sidebar">
    <div class="panel"><h3>Network Nodes</h3><div id="node-list"></div></div>
    <div class="panel">
      <h3>Toggle Layers</h3>
      <button class="btn on" id="btn-edges"   onclick="toggleLayer('edges')">Network Edges</button>
      <button class="btn on" id="btn-weights" onclick="toggleLayer('weights')">Edge Weights</button>
    </div>
    <div class="panel">
      <h3>Scenario Routes</h3>
      <p style="font-size:0.72rem;color:#94a3b8;margin-bottom:6px">Click a card to highlight its route on the map.</p>
      <div id="sc-list"></div>
    </div>
    <div class="panel" style="font-size:0.74rem;color:#94a3b8;line-height:1.7">
      <h3>Info</h3>
      Primary algorithm: <b style="color:#7dd3fc">Dijkstra</b><br>
      Comparison: <b style="color:#f87171">A*</b><br>
      Time: O(m log n) &nbsp; Space: O(n + m)<br>
      n = 6 nodes, m = 9 edges
    </div>
  </div>
</div>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
(function () {
  var NODES     = __NODES__;
  var EDGES     = __EDGES__;
  var SCENARIOS = __SCENARIOS__;
  var ROUTE_COLORS = ['#e74c3c','#2980b9','#27ae60','#d35400','#8e44ad'];

  if (typeof L === 'undefined') {
    document.getElementById('map').innerHTML =
      '<div style="display:flex;align-items:center;justify-content:center;height:100%;'
      + 'background:#16213e;color:#94a3b8;text-align:center;padding:40px">'
      + '<div><p style="font-size:1.1rem;color:#ef4444;margin-bottom:8px">Map library not loaded</p>'
      + '<p>Open this file in a browser with an internet connection (requires Leaflet CDN).</p></div></div>';
    buildSidebar();
    return;
  }

  var map = L.map('map', { center: [52.505, 13.335], zoom: 13 });
  L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
    attribution: '&copy; OpenStreetMap contributors &copy; CARTO',
    subdomains: 'abcd', maxZoom: 19
  }).addTo(map);

  var edgeGroup   = L.layerGroup().addTo(map);
  var weightGroup = L.layerGroup().addTo(map);

  EDGES.forEach(function (e) {
    L.polyline(e.coords, { color: '#4a6fa5', weight: 2.5, opacity: 0.7, dashArray: '7 5' })
      .bindTooltip(e.from + ' &#x2194; ' + e.to + '<br>' + e.weight + ' min &bull; ' + e.line, { sticky: true })
      .addTo(edgeGroup);
    var wIcon = L.divIcon({
      html: '<div style="font-size:10px;color:#94a3b8;background:#16213e;'
            + 'padding:1px 5px;border-radius:4px;border:1px solid #334155;white-space:nowrap">'
            + e.weight + 'm</div>',
      className: '', iconSize: [36, 16], iconAnchor: [18, 8]
    });
    L.marker([e.midLat, e.midLon], { icon: wIcon }).addTo(weightGroup);
  });

  var routeGroups = SCENARIOS.map(function (s, i) {
    var g = L.layerGroup();
    L.polyline(s.coords, { color: ROUTE_COLORS[i % ROUTE_COLORS.length], weight: 5, opacity: 0.92 })
      .bindTooltip('<b>' + s.label + '</b><br>' + s.cost + ' min', { sticky: true })
      .addTo(g);
    return g;
  });

  var activeRoute = -1;
  window.showRoute = function (i) {
    routeGroups.forEach(function (g, idx) { if (map.hasLayer(g)) map.removeLayer(g); });
    if (activeRoute !== i) { routeGroups[i].addTo(map); activeRoute = i; }
    else { activeRoute = -1; }
    document.querySelectorAll('.sc-card').forEach(function (c, idx) {
      c.style.opacity = (activeRoute === -1 || idx === activeRoute) ? '1' : '0.4';
    });
  };

  NODES.forEach(function (n) {
    var icon = L.divIcon({
      html: '<div style="background:' + n.color + ';color:#fff;border-radius:50%;'
            + 'width:40px;height:40px;display:flex;align-items:center;justify-content:center;'
            + 'font-size:18px;box-shadow:0 3px 10px rgba(0,0,0,.5);'
            + 'border:2.5px solid rgba(255,255,255,.7)">' + n.sym + '</div>',
      className: '', iconSize: [40, 40], iconAnchor: [20, 20]
    });
    L.marker([n.lat, n.lon], { icon: icon })
      .bindPopup('<b style="font-size:14px">' + n.sym + ' ' + n.name + '</b><br>'
                 + '<span style="color:#666">Role: ' + n.label + '</span><br>'
                 + '<span style="color:#888;font-size:11px">'
                 + n.lat.toFixed(4) + ', ' + n.lon.toFixed(4) + '</span>')
      .bindTooltip(n.name + ' (' + n.label + ')')
      .addTo(map);
  });

  var layerMap = { edges: edgeGroup, weights: weightGroup };
  window.toggleLayer = function (name) {
    var btn = document.getElementById('btn-' + name);
    if (map.hasLayer(layerMap[name])) { map.removeLayer(layerMap[name]); btn.classList.remove('on'); }
    else { map.addLayer(layerMap[name]); btn.classList.add('on'); }
  };

  buildSidebar();

  function buildSidebar() {
    var nl = document.getElementById('node-list');
    NODES.forEach(function (n) {
      nl.innerHTML += '<div class="node-row">'
        + '<div class="dot" style="background:' + n.color + '"></div>'
        + '<span><b>' + n.sym + ' ' + n.label + '</b> &mdash; ' + n.name + '</span></div>';
    });
    var sl = document.getElementById('sc-list');
    SCENARIOS.forEach(function (s, i) {
      sl.innerHTML += '<div class="sc-card" style="border-left-color:'
        + ROUTE_COLORS[i % ROUTE_COLORS.length] + '" onclick="showRoute(' + i + ')">'
        + '<div class="sc-title">S' + (i + 1) + ': ' + s.label + '</div>'
        + '<div class="sc-path">' + s.path + '</div>'
        + '<div class="sc-info">&#x23F1; ' + s.cost + ' min</div></div>';
    });
  }
})();
</script>
</body>
</html>"""


def generate_leaflet_map(graph: Graph, scenarios: List[dict]) -> str:
    sym = {
        "Home": "&#x1F3E0;", "University": "&#x1F393;", "Hospital": "&#x1F3E5;",
        "Work": "&#x1F3E2;", "NachBar": "&#x1F37A;", "Friends": "&#x1F465;",
    }

    nodes_data = [
        {"name": n.name, "label": n.label, "lat": n.lat, "lon": n.lon,
         "color": n.color, "sym": sym.get(n.label, "&#x1F4CD;")}
        for n in graph.nodes.values()
    ]

    drawn, edges_data = set(), []
    for name, edges in graph.adjacency.items():
        for edge in edges:
            key = tuple(sorted([name, edge.destination]))
            if key not in drawn:
                drawn.add(key)
                n1, n2 = graph.nodes[name], graph.nodes[edge.destination]
                edges_data.append({
                    "from": name, "to": edge.destination,
                    "weight": edge.weight, "line": edge.line,
                    "coords": [[n1.lat, n1.lon], [n2.lat, n2.lon]],
                    "midLat": (n1.lat + n2.lat) / 2,
                    "midLon": (n1.lon + n2.lon) / 2,
                })

    scenarios_data = []
    for sc in scenarios:
        if len(sc.get("path", [])) >= 2:
            scenarios_data.append({
                "label": sc["name"],
                "path": " &rarr; ".join(sc["path"]),
                "cost": sc["cost"],
                "coords": [[graph.nodes[n].lat, graph.nodes[n].lon] for n in sc["path"]],
            })

    html = MAP_HTML \
        .replace("__NODES__",     json.dumps(nodes_data,     ensure_ascii=False)) \
        .replace("__EDGES__",     json.dumps(edges_data,     ensure_ascii=False)) \
        .replace("__SCENARIOS__", json.dumps(scenarios_data, ensure_ascii=False))

    out = os.path.join(OUTPUT_DIR, "berlin_map.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    return out
