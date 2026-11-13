from pathlib import Path
from unittest import TestCase

from src.graph import TestRepository, build_graph

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
FULL_DEPTH = 4
REVISIT_DEPTH = 3
ROOT_ONLY = 0


class GraphTests(TestCase):
    def test_diamond(self):
        repo = TestRepository(EXAMPLES / "diamond.yaml")
        graph = build_graph("A", repo, FULL_DEPTH)
        self.assertEqual(graph["B"], ("D",))
        self.assertEqual(graph["C"], ("D",))
        self.assertEqual(graph["E"], ())

    def test_cycle_edge_is_preserved(self):
        repo = TestRepository(EXAMPLES / "cycle.yaml")
        graph = build_graph("A", repo, FULL_DEPTH)
        self.assertEqual(graph, {"A": ("B",), "B": ("C",), "C": ("A",)})

    def test_revisit_from_shorter_path(self):
        repo = TestRepository(EXAMPLES / "revisit.yaml")
        graph = build_graph("A", repo, REVISIT_DEPTH)
        self.assertEqual(graph["D"], ("E",))

    def test_zero_depth(self):
        repo = TestRepository(EXAMPLES / "diamond.yaml")
        self.assertEqual(build_graph("A", repo, ROOT_ONLY), {"A": ()})
