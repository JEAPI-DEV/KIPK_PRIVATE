import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from model import Point, Edge, Box, Graph


class TestPoint(unittest.TestCase):
    """Tests für die Point-Klasse."""

    def test_equality_same_position(self):
        p1 = Point((0, 0), "P0")
        p2 = Point((0, 0), "P1")
        self.assertEqual(p1, p2, "Punkte mit gleicher Position sollten gleich sein")

    def test_equality_different_position(self):
        p1 = Point((0, 0), "P0")
        p2 = Point((1, 1), "P1")
        self.assertNotEqual(p1, p2, "Punkte mit unterschiedlicher Position sollten ungleich sein")

    def test_repr(self):
        p = Point((2, 3), "P5")
        self.assertEqual(repr(p), "P5((2, 3))")


class TestEdge(unittest.TestCase):
    """Tests für die Edge-Klasse."""

    def setUp(self):
        self.p0 = Point((0, 0), "P0")
        self.p1 = Point((0, 2), "P1")
        self.p3 = Point((2, 0), "P3")

    def test_undirected_equality(self):
        """Edge(A,B) == Edge(B,A) — ungerichtete Gleichheit."""
        e_ab = Edge(self.p0, self.p1)
        e_ba = Edge(self.p1, self.p0)
        self.assertEqual(e_ab, e_ba, "Ungerichtete Kanten sollten gleich sein")

    def test_directed_equality(self):
        e1 = Edge(self.p0, self.p1)
        e2 = Edge(self.p0, self.p1)
        self.assertEqual(e1, e2, "Gleiche Kanten sollten gleich sein")

    def test_different_edges(self):
        e1 = Edge(self.p0, self.p1)
        e2 = Edge(self.p0, self.p3)
        self.assertNotEqual(e1, e2, "Unterschiedliche Kanten sollten ungleich sein")

    def test_select(self):
        e = Edge(self.p0, self.p1)
        self.assertFalse(e.selected)
        e.select("red")
        self.assertTrue(e.selected)
        self.assertEqual(e.color, "red")

    def test_position_horizontal(self):
        e = Edge(self.p0, self.p1)
        self.assertEqual(e.position, (0, 1))

    def test_position_vertical(self):
        e = Edge(self.p0, self.p3)
        self.assertEqual(e.position, (1, 0))

    def test_no_debug_print(self):
        """Stellt sicher, dass __eq__ keinen Debug-Print ausgibt."""
        e1 = Edge(self.p0, self.p1)
        e2 = Edge(self.p0, self.p1)
        import io
        from contextlib import redirect_stdout
        f = io.StringIO()
        with redirect_stdout(f):
            e1 == e2
        self.assertEqual(f.getvalue(), "", "__eq__ sollte nichts ausgeben")


class TestBox(unittest.TestCase):
    """Tests für die Box-Klasse."""

    def setUp(self):
        p0 = Point((0, 0), "P0")
        p1 = Point((0, 2), "P1")
        p3 = Point((2, 0), "P3")
        p4 = Point((2, 2), "P4")
        self.top = Edge(p0, p1)
        self.right = Edge(p1, p4)
        self.bottom = Edge(p3, p4)
        self.left = Edge(p0, p3)

    def test_not_complete_initially(self):
        box = Box(edges=[self.top, self.right, self.bottom, self.left])
        self.assertFalse(box.is_complete())

    def test_complete_when_all_selected(self):
        for e in [self.top, self.right, self.bottom, self.left]:
            e.select("red")
        box = Box(edges=[self.top, self.right, self.bottom, self.left])
        self.assertTrue(box.is_complete())

    def test_claim(self):
        box = Box(edges=[self.top, self.right, self.bottom, self.left])
        self.assertEqual(box.owner, "")
        box.claim("red")
        self.assertEqual(box.owner, "red")


class TestGraph(unittest.TestCase):
    """Tests für die Graph-Klasse."""

    def test_add_node(self):
        g = Graph()
        p = Point((0, 0), "P0")
        g.add_node(p)
        self.assertIn(p, g.nodes)
        self.assertIn(p, g.adjacency)

    def test_add_edge(self):
        g = Graph()
        p0 = Point((0, 0), "P0")
        p1 = Point((0, 2), "P1")
        g.add_node(p0)
        g.add_node(p1)
        g.add_edge(p0, p1)
        self.assertEqual(len(g.adjacency[p0]), 1)
        self.assertEqual(len(g.adjacency[p1]), 1)

    def test_get_edge(self):
        g = Graph()
        p0 = Point((0, 0), "P0")
        p1 = Point((0, 2), "P1")
        g.add_node(p0)
        g.add_node(p1)
        g.add_edge(p0, p1)
        edge = g.get_edge(p0, p1)
        assert edge is not None
        self.assertEqual(edge.point_one, p0)
        self.assertEqual(edge.point_two, p1)

    def test_get_edge_not_found(self):
        g = Graph()
        p0 = Point((0, 0), "P0")
        p1 = Point((0, 2), "P1")
        p2 = Point((2, 0), "P2")
        g.add_node(p0)
        g.add_node(p1)
        g.add_node(p2)
        g.add_edge(p0, p1)
        edge = g.get_edge(p0, p2)
        self.assertIsNone(edge)

    def test_get_available_edges(self):
        g = Graph()
        p0 = Point((0, 0), "P0")
        p1 = Point((0, 2), "P1")
        p2 = Point((2, 0), "P2")
        g.add_node(p0)
        g.add_node(p1)
        g.add_node(p2)
        g.add_edge(p0, p1)
        g.add_edge(p0, p2)
        available = g.get_available_edges()
        self.assertEqual(len(available), 2)
        # Eine Kante auswählen
        edge = g.get_edge(p0, p1)
        assert edge is not None
        edge.select("red")
        available = g.get_available_edges()
        self.assertEqual(len(available), 1)


if __name__ == "__main__":
    unittest.main()
