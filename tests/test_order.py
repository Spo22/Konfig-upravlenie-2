from unittest import TestCase

from src.order import load_order


class OrderTests(TestCase):
    def test_shared_dependency(self):
        graph = {"A": ("B", "C"), "B": ("D",), "C": ("D",), "D": ()}
        self.assertEqual(load_order(graph, "A"), ["D", "B", "C"])

    def test_root_only(self):
        self.assertEqual(load_order({"A": ()}, "A"), [])

    def test_cycle_has_no_order(self):
        graph = {"A": ("B",), "B": ("A",)}
        with self.assertRaisesRegex(ValueError, "cycle"):
            load_order(graph, "A")
