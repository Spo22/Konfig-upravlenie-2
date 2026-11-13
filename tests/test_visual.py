from unittest import TestCase

from src.visual import ascii_tree, plantuml

DEPTH = 3


class VisualTests(TestCase):
    def test_cycle_and_shared_markers(self):
        graph = {"A": ("B", "C"), "B": ("A", "C"), "C": ()}
        tree = ascii_tree(graph, "A", DEPTH)
        self.assertIn("A [cycle]", tree)
        self.assertIn("C [shared]", tree)
        self.assertIn("|-- B", tree)

    def test_plantuml_contains_nodes_and_edges(self):
        diagram = plantuml({"A": ("B",), "B": ()})
        self.assertIn('rectangle "A" as n0', diagram)
        self.assertIn("n0 --> n1", diagram)
        self.assertTrue(diagram.endswith("@enduml\n"))
