from model import Graph, Point, Edge, Box
from view import GameView
from game_model import Player, HumanPlayer, RandomNPC
from typing import List, Dict, Tuple


class GraphController:
    """
    Spezifische Logik für ein Spiel, das ein 5x5-Grid verwendet.
    Nutzt intern einen allgemeinen Graphen (GameGraph).
    Angenommen, bei einem 5x5-Raster (UI-Raster mit Knoten und Kanten) ergeben sich 9 Knoten, die folgendermaßen
    angeordnet sind (zeilenweise):
    0   1   2
    3   4   5
    6   7   8
    """

    def __init__(self, grid_size: int = 5) -> None:
        self.graph = Graph()
        self.grid_size = grid_size
        self.boxes: List[Box] = []
        self.scores: Dict[str, int] = {}
        self.last_selected_edge = None
        self.setup_grid()

    def setup_grid(self) -> None:

        point_index = 0
        # Knoten an den "geraden" Positionen hinzufügen.
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                if i % 2 == 0 and j % 2 == 0:
                    node = Point((i, j), f"P{point_index}")
                    self.graph.add_node(node)
                    point_index += 1
        self.add_edges()
        self._setup_boxes()

    def add_edges(self) -> None:

        points = self.graph.nodes
        if len(points) == 9:
            edges = [
                Edge(points[0], points[1]), Edge(points[0], points[3]),
                Edge(points[1], points[2]), Edge(points[1], points[4]),
                Edge(points[2], points[5]), Edge(points[3], points[4]),
                Edge(points[3], points[6]), Edge(points[4], points[5]),
                Edge(points[4], points[7]), Edge(points[5], points[8]),
                Edge(points[6], points[7]), Edge(points[7], points[8])
            ]

            for edge in edges:
                self.graph.add_edge(edge.point_one, edge.point_two)

    def _setup_boxes(self) -> None:
        """
        Erstellt die Boxen für das 3x3-Punkte-Gitter (4 Boxen).
        Jede Box besteht aus 4 Kanten: oben, rechts, unten, links.
        """
        points = self.graph.nodes
        # Box-Definitionen: (top-left, top-right, bottom-left, bottom-right)
        box_defs = [
            (0, 1, 3, 4),  # Oben-links
            (1, 2, 4, 5),  # Oben-rechts
            (3, 4, 6, 7),  # Unten-links
            (4, 5, 7, 8),  # Unten-rechts
        ]
        for tl, tr, bl, br in box_defs:
            top = self.graph.get_edge(points[tl], points[tr])
            right = self.graph.get_edge(points[tr], points[br])
            bottom = self.graph.get_edge(points[bl], points[br])
            left = self.graph.get_edge(points[tl], points[bl])
            if top is None or right is None or bottom is None or left is None:
                raise ValueError("Box-Kanten müssen im Graphen existieren")
            box = Box(edges=[top, right, bottom, left])
            self.boxes.append(box)

    def __select_edge(self, a: Point, b: Point, color: str) -> bool:
        """
        Wählt eine Kante aus. Markiert beide Richtungen der Kante
        im Graphen als ausgewählt.
        """
        edge = Edge(a, b)
        edges = self.graph.get_edges()
        found = False

        for e in edges:
            if edge == e:
                e.select(color)
                found = True

        if found:
            self.last_selected_edge = edge
        return found

    def select_edge_point_number(self, a: int, b: int, color: str) -> bool:
        return self.__select_edge(self.graph.nodes[a],
                                  self.graph.nodes[b],
                                  color)

    def check_box(self, color: str) -> int:
        """
        Prüft, ob durch die letzte Kante eine oder mehrere Boxen
        vervollständigt wurden. Gibt die Anzahl der neu vervollständigten
        Boxen zurück.
        """
        completed = 0
        for box in self.boxes:
            if box.owner == "" and box.is_complete():
                box.claim(color)
                self.scores[color] = self.scores.get(color, 0) + 1
                completed += 1
        return completed

    def is_game_over(self) -> bool:
        """Prüft, ob alle Boxen beansprucht sind (Spielende)."""
        return all(box.owner != "" for box in self.boxes)

    def get_available_moves(self) -> List[Tuple[int, int]]:
        """Gibt verfügbare Züge als Liste von (point_index_a, point_index_b) zurück."""
        moves = []
        for edge in self.graph.get_available_edges():
            idx_a = self.graph.nodes.index(edge.point_one)
            idx_b = self.graph.nodes.index(edge.point_two)
            moves.append((idx_a, idx_b))
        return moves

    def get_scores(self) -> Dict[str, int]:
        """Gibt die aktuelle Punktestand-Übersicht zurück."""
        return self.scores.copy()

    def get_winner(self) -> str:
        """
        Gibt die Farbe des Gewinners zurück.
        Leerer String bei Unentschieden.
        """
        if not self.scores:
            return ""
        max_score = max(self.scores.values())
        winners = [color for color, score in self.scores.items() if score == max_score]
        if len(winners) > 1:
            return ""  # Unentschieden
        return winners[0]

    def __repr__(self) -> str:
        return repr(self.graph)


class PlayerController:
    """
    Verwaltet die Spieler und den aktuellen Zug.
    """
    def __init__(self, player1: Player, player2: Player):
        self.player1 = player1
        self.player2 = player2
        self.current_player = player1
        self.other_player = player2

    def get_player_edge(self, available_moves: List[Tuple[int, int]]) -> Tuple[int, int]:
        """Holt den Zug vom aktuellen Spieler und gibt ihn zurück."""
        edge = self.current_player.get_move(available_moves)
        return edge

    def switch_player(self):
        tmp = self.current_player
        self.current_player = self.other_player
        self.other_player = tmp

    def get_color(self):
        return self.current_player.color

    def get_current_name(self):
        return self.current_player.name


class Game:
    """
    Hauptspielklasse, die den Spielablauf steuert.
    Implementiert die Extra-Turn-Regel: Wenn ein Spieler eine Box
    vervollständigt, darf er nochmal ziehen.
    """
    def __init__(self, graph_controller: GraphController,
                 player_controller: PlayerController,
                 view: GameView):

        self.graph_controller = graph_controller
        self.player_controller = player_controller
        self.view = view

    def start(self):
        """Startet den Spielablauf."""
        self.view.display(self.graph_controller)

        while not self.graph_controller.is_game_over():
            available = self.graph_controller.get_available_moves()

            if not available:
                break

            # Zug vom Spieler holen
            edge = self.player_controller.get_player_edge(available)

            # Eingabe validieren
            if not self._is_valid_move(edge, available):
                print("Ungültiger Zug. Bitte erneut versuchen.")
                continue

            # Kante auswählen
            success = self.graph_controller.select_edge_point_number(
                int(edge[0]), int(edge[1]),
                self.player_controller.get_color())

            if not success:
                print("Kante konnte nicht ausgewählt werden. Bitte erneut versuchen.")
                continue

            # Boxen prüfen
            completed = self.graph_controller.check_box(
                self.player_controller.get_color())

            # Extra-Turn-Regel: Bei vervollständigter Box nochmal ziehen
            if completed == 0:
                self.player_controller.switch_player()

            # Spielfeld anzeigen
            self.view.display(self.graph_controller)

        # Spielende
        self._show_result()

    def _is_valid_move(self, edge: Tuple[int, int],
                       available: List[Tuple[int, int]]) -> bool:
        """Prüft, ob der Zug in den verfügbaren Zügen enthalten ist."""
        return edge in available or (edge[1], edge[0]) in available

    def _show_result(self):
        """Zeigt das Endergebnis an."""
        scores = self.graph_controller.get_scores()
        winner = self.graph_controller.get_winner()

        print("\n=== SPIELENDE ===")
        for color, score in scores.items():
            print(f"  {color}: {score} Boxen")

        if winner:
            print(f"  Gewinner: {winner}!")
        else:
            print("  Unentschieden!")


if __name__ == "__main__":

    game = Game(graph_controller=GraphController(grid_size=5),
                player_controller=PlayerController(
                    player1=HumanPlayer("Player 1", "red"),
                    player2=RandomNPC("NPC", "green")),
                view=GameView())
    game.start()
