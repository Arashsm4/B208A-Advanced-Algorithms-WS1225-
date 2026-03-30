from dataclasses import dataclass, field
from typing import List, Dict


@dataclass
class Node:
    name: str
    label: str
    lat: float
    lon: float
    color: str = "#3498db"
    is_hospital: bool = False

    def __hash__(self):
        return hash(self.name)


@dataclass
class Edge:
    destination: str
    weight: float
    line: str = ""


class Graph:
    def __init__(self):
        self.nodes: Dict[str, Node] = {}
        self.adjacency: Dict[str, List[Edge]] = {}

    def add_node(self, node: Node):
        self.nodes[node.name] = node
        self.adjacency[node.name] = []

    def add_edge(self, from_name: str, to_name: str, weight: float,
                 line: str = "", bidirectional: bool = True):
        self.adjacency[from_name].append(Edge(to_name, weight, line))
        if bidirectional:
            self.adjacency[to_name].append(Edge(from_name, weight, line))

    def get_neighbors(self, name: str) -> List[Edge]:
        return self.adjacency.get(name, [])

    def hospital_nodes(self) -> List[str]:
        return [n for n, node in self.nodes.items() if node.is_hospital]

    def node_count(self) -> int:
        return len(self.nodes)

    def edge_count(self) -> int:
        return sum(len(v) for v in self.adjacency.values()) // 2

    def print_summary(self):
        print(f"  Graph: {self.node_count()} nodes, {self.edge_count()} edges\n")
        print(f"  {'Label':<14} {'Name':<28} {'Lat':>8} {'Lon':>8}  Hospital")
        print("  " + "-" * 66)
        for nd in self.nodes.values():
            h = "yes" if nd.is_hospital else ""
            print(f"  {nd.label:<14} {nd.name:<28} {nd.lat:>8.4f} {nd.lon:>8.4f}  {h}")
        print()
        print(f"  {'From':<28} {'To':<28} {'Min':>5}  Line")
        print("  " + "-" * 72)
        drawn = set()
        for name, edges in self.adjacency.items():
            for edge in edges:
                key = tuple(sorted([name, edge.destination]))
                if key not in drawn:
                    drawn.add(key)
                    print(f"  {name:<28} {edge.destination:<28} {edge.weight:>5.0f}  {edge.line}")


def build_berlin_graph() -> "Graph":
    g = Graph()

    g.add_node(Node("Theodor-Heuss-Platz", "Home",       52.5066, 13.2933, "#e74c3c"))
    g.add_node(Node("GISMA Berlin",        "University", 52.4985, 13.3762, "#3498db"))
    g.add_node(Node("Charité Mitte",       "Hospital",   52.5258, 13.3773, "#2ecc71", is_hospital=True))
    g.add_node(Node("Siemens Berlin",      "Work",       52.5352, 13.2706, "#f39c12"))
    g.add_node(Node("Nollendorfplatz",     "NachBar",    52.4991, 13.3538, "#9b59b6"))
    g.add_node(Node("Tempelhof",           "Friends",    52.4720, 13.3840, "#e91e63"))

    g.add_edge("Theodor-Heuss-Platz", "Nollendorfplatz", 12, "U2")
    g.add_edge("Theodor-Heuss-Platz", "GISMA Berlin",    16, "U2 / S-Bahn")
    g.add_edge("Theodor-Heuss-Platz", "Siemens Berlin",  15, "S-Bahn / U2")
    g.add_edge("GISMA Berlin",        "Charité Mitte",   10, "S1 / Walk")
    g.add_edge("GISMA Berlin",        "Tempelhof",       12, "U6 / S-Bahn")
    g.add_edge("Nollendorfplatz",     "Charité Mitte",   10, "U2 / U6")
    g.add_edge("Nollendorfplatz",     "Tempelhof",       18, "U4 / Bus")
    g.add_edge("Nollendorfplatz",     "Siemens Berlin",  19, "U2 / U7")
    g.add_edge("Siemens Berlin",      "Charité Mitte",   25, "U7 / S-Bahn")

    return g
