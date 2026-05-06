import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from controller import GraphController
from model import Box


class TestGraphController(unittest.TestCase):
    """Tests für die GraphController-Klasse (Spielbrett-Logik)."""

    def setUp(self):
        self.gc = GraphController(grid_size=5)

    def test_initial_state(self):
        self.assertEqual(len(self.gc.boxes), 4, "3x3-Gitter sollte 4 Boxen haben")
        self.assertEqual(len(self.gc.get_available_moves()), 12, "3x3-Gitter sollte 12 Kanten haben")
        self.assertFalse(self.gc.is_game_over(), "Spiel sollte nicht sofort vorbei sein")

    def test_select_edge(self):
        result = self.gc.select_edge_point_number(0, 1, "red")
        self.assertTrue(result, "Gültige Kante sollte ausgewählt werden können")

    def test_select_invalid_edge(self):
        result = self.gc.select_edge_point_number(0, 8, "red")
        self.assertFalse(result, "Ungültige Kante sollte nicht ausgewählt werden können")

    def test_check_box_completion(self):
        """Vervollständige eine Box und prüfe, ob sie erkannt wird."""
        self.gc.select_edge_point_number(0, 1, "red")
        self.gc.select_edge_point_number(1, 4, "red")
        self.gc.select_edge_point_number(3, 4, "red")
        completed = self.gc.check_box("red")
        self.assertEqual(completed, 0, "Box sollte noch nicht komplett sein")

        # Letzte Kante hinzufügen
        self.gc.select_edge_point_number(0, 3, "red")
        completed = self.gc.check_box("red")
        self.assertEqual(completed, 1, "Genau eine Box sollte vervollständigt sein")
        self.assertEqual(self.gc.get_scores()["red"], 1)

    def test_game_over(self):
        """Prüfe, ob das Spiel endet, wenn alle Boxen beansprucht sind."""
        # Box 0 (oben-links): Kanten 0-1, 1-4, 3-4, 0-3
        self.gc.select_edge_point_number(0, 1, "red")
        self.gc.select_edge_point_number(1, 4, "red")
        self.gc.select_edge_point_number(3, 4, "red")
        self.gc.select_edge_point_number(0, 3, "red")
        self.gc.check_box("red")

        # Box 1 (oben-rechts): Kanten 1-2, 2-5, 4-5, 1-4 (bereits selected)
        self.gc.select_edge_point_number(1, 2, "green")
        self.gc.select_edge_point_number(2, 5, "green")
        self.gc.select_edge_point_number(4, 5, "green")
        self.gc.check_box("green")

        # Box 2 (unten-links): Kanten 3-4 (selected), 4-7, 6-7, 3-6
        self.gc.select_edge_point_number(4, 7, "red")
        self.gc.select_edge_point_number(6, 7, "red")
        self.gc.select_edge_point_number(3, 6, "red")
        self.gc.check_box("red")

        # Box 3 (unten-rechts): Kanten 4-5 (selected), 5-8, 7-8, 4-7 (selected)
        self.gc.select_edge_point_number(5, 8, "green")
        self.gc.select_edge_point_number(7, 8, "green")
        self.gc.check_box("green")

        self.assertTrue(self.gc.is_game_over(), "Spiel sollte vorbei sein")

    def test_get_winner(self):
        """Prüfe die Gewinner-Ermittlung."""
        # Kein Gewinner am Anfang
        self.assertEqual(self.gc.get_winner(), "")

        # Box für red vervollständigen
        self.gc.select_edge_point_number(0, 1, "red")
        self.gc.select_edge_point_number(1, 4, "red")
        self.gc.select_edge_point_number(3, 4, "red")
        self.gc.select_edge_point_number(0, 3, "red")
        self.gc.check_box("red")
        self.assertEqual(self.gc.get_winner(), "red")

    def test_available_moves_decrease(self):
        """Verfügbare Züge sollten nach jeder Auswahl abnehmen."""
        initial = len(self.gc.get_available_moves())
        self.gc.select_edge_point_number(0, 1, "red")
        after = len(self.gc.get_available_moves())
        self.assertEqual(after, initial - 1, "Ein Zug weniger sollte verfügbar sein")


if __name__ == "__main__":
    unittest.main()
