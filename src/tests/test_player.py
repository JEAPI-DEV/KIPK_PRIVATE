import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from game_model import Player, HumanPlayer, RandomNPC
from controller import GraphController


class TestPlayerABC(unittest.TestCase):
    """Tests für die Player-Abstrakte Basisklasse."""

    def test_cannot_instantiate_abstract(self):
        """Player als ABC sollte nicht direkt instanziiert werden können."""
        with self.assertRaises(TypeError):
            Player("Test", "red")

    def test_human_player_is_player(self):
        p = HumanPlayer("Human", "red")
        self.assertIsInstance(p, Player)

    def test_random_npc_is_player(self):
        p = RandomNPC("NPC", "green")
        self.assertIsInstance(p, Player)


class TestRandomNPC(unittest.TestCase):
    """Tests für den RandomNPC-Spieler."""

    def setUp(self):
        self.gc = GraphController(grid_size=5)
        self.npc = RandomNPC("NPC", "green")

    def test_returns_valid_move(self):
        available = self.gc.get_available_moves()
        move = self.npc.get_move(available)
        self.assertEqual(len(move), 2, "Zug sollte ein Tupel mit 2 Elementen sein")
        self.assertIn(move, available, "Zug sollte in den verfügbaren Zügen sein")

    def test_returns_different_moves(self):
        """Bei mehreren Aufrufen sollten (meistens) verschiedene Züge zurückgegeben werden."""
        available = self.gc.get_available_moves()
        moves = set()
        for _ in range(20):
            move = self.npc.get_move(available)
            moves.add(move)
        # Bei 12 verfügbaren Kanten und 20 Versuchen sollten wir
        # mehr als 1 verschiedenen Zug bekommen
        self.assertGreater(len(moves), 1, "RandomNPC sollte verschiedene Züge wählen")

    def test_move_from_single_option(self):
        """Wenn nur ein Zug verfügbar ist, sollte dieser gewählt werden."""
        # Alle Kanten außer einer auswählen
        available = self.gc.get_available_moves()
        for move in available[:-1]:
            self.gc.select_edge_point_number(move[0], move[1], "red")
        last_available = self.gc.get_available_moves()
        self.assertEqual(len(last_available), 1)
        move = self.npc.get_move(last_available)
        self.assertIn(move, last_available)


class TestHumanPlayer(unittest.TestCase):
    """Tests für den HumanPlayer (mit simulierter Eingabe)."""

    def test_human_player_attributes(self):
        p = HumanPlayer("Alice", "blue")
        self.assertEqual(p.name, "Alice")
        self.assertEqual(p.color, "blue")


if __name__ == "__main__":
    unittest.main()
