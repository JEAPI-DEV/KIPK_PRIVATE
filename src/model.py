
from dataclasses import dataclass, field
from typing import Tuple, List, Dict, Optional


@dataclass(frozen=True, slots=True)
class Point:
    """Repräsentiert einen Knotenpunkt im Spielfeld."""
    position: Tuple[int, int]
    name: str

    def __repr__(self) -> str:
        return f"{self.name}({self.position})"

    def __eq__(self, o):
        if self.position[0] == o.position[0] and self.position[1] == o.position[1]:
            return True
        return False


@dataclass
class Edge:
    """Repräsentiert eine Kante zwischen zwei Punkten im Spielfeld."""
    point_one: Point
    point_two: Point
    selected: bool = False
    color: str = ""

    @property
    def position(self) -> Tuple[int, int]:
        p1 = self.point_one.position
        p2 = self.point_two.position
        # Berechne die mittlere Position zwischen den Punkten
        if abs(p1[0] - p2[0]) <= 1:
            # x - Achse
            return (p1[0], min(p1[1], p2[1]) + 1)
        else:
            # Y - Achse
            return (min(p1[0], p2[0]) + 1, p1[1])

    @property
    def name(self) -> str:
        return f"{self.point_one.name} - {self.point_two.name}"

    def select(self, color: str) -> None:
        self.selected = True
        self.color = color

    def __eq__(self, o):
        # Ungleichgerichtete Kanten: Edge(A,B) == Edge(B,A)
        if self.point_one == o.point_one and self.point_two == o.point_two:
            return True
        if self.point_one == o.point_two and self.point_two == o.point_one:
            return True
        return False


@dataclass
class Box:
    """Repräsentiert eine Box (Zelle) im Spielfeld, die aus 4 Kanten besteht."""
    edges: List[Edge] = field(default_factory=list)
    owner: str = ""

    def is_complete(self) -> bool:
        """Prüft, ob alle 4 Kanten der Box ausgewählt sind."""
        return all(edge.selected for edge in self.edges)

    def claim(self, color: str) -> None:
        """Beansprucht die Box für einen Spieler."""
        self.owner = color


class Graph:
    """
    Eine allgemeine Graph-Klasse, die Knoten und Kanten verwaltet.
    """

    def __init__(self) -> None:
        self.adjacency: Dict[Point, List[Edge]] = {}
        self.nodes: List[Point] = []

    def add_node(self, node: Point) -> None:
        self.adjacency.setdefault(node, [])
        self.nodes.append(node)

    def add_edge(self, a: Point, b: Point) -> None:
        edge_ab = Edge(a, b)
        edge_ba = Edge(b, a)
        self.adjacency[a].append(edge_ab)
        self.adjacency[b].append(edge_ba)

    def get_edges(self) -> List[Edge]:
        edge_list = []
        for ed_list in self.adjacency.values():
            for edge in ed_list:
                edge_list.append(edge)
        return edge_list

    def get_edge(self, a: Point, b: Point) -> Optional[Edge]:
        """Findet eine Kante zwischen zwei Punkten im Graphen."""
        for edge in self.adjacency.get(a, []):
            if edge.point_one == a and edge.point_two == b:
                return edge
        return None

    def get_available_edges(self) -> List[Edge]:
        """Gibt alle noch nicht ausgewählten Kanten zurück (ohne Duplikate).
        Berücksichtigt, dass eine Kante in beide Richtungen gespeichert wird
        und in beiden als ausgewählt markiert sein kann.
        """
        seen = set()
        selected_keys = set()
        # Zuerst alle ausgewählten Kanten-Positionen sammeln
        for edge in self.get_edges():
            if edge.selected:
                key = tuple(sorted([edge.point_one.position, edge.point_two.position]))
                selected_keys.add(key)
        # Dann alle nicht ausgewählten Kanten ohne Duplikate zurückgeben
        available = []
        for edge in self.get_edges():
            key = tuple(sorted([edge.point_one.position, edge.point_two.position]))
            if key not in selected_keys and key not in seen:
                seen.add(key)
                available.append(edge)
        return available

    def __repr__(self) -> str:
        out = "Graph adjacency list:\n"
        for node, edges in self.adjacency.items():
            edge_names = [edge.name for edge in edges]
            out += f"{node.name}: {edge_names}\n"
        return out
