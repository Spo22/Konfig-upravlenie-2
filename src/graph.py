from .config import LETTER, ZERO_DEPTH, read_yaml


class TestRepository:
    def __init__(self, path):
        self.graph = read_yaml(path)
        if not isinstance(self.graph, dict):
            raise ValueError("Test repository: expected a mapping")
        for node, children in self.graph.items():
            self.validate_node(node)
            if not isinstance(children, list):
                raise ValueError(f"{node}: expected a dependency list")
            for child in children:
                self.validate_node(child)
                if child not in self.graph:
                    raise ValueError(f"Undeclared package: {child}")

    def validate_node(self, node):
        if not isinstance(node, str) or not LETTER.fullmatch(node):
            raise ValueError(f"Expected a single uppercase letter: {node}")

    def dependencies(self, node):
        if node not in self.graph:
            raise ValueError(f"Unknown test package: {node}")
        return self.graph[node]


def build_graph(root, repository, max_depth):
    graph = {}
    best_depth = {}

    def visit(node, depth):
        if node in best_depth and best_depth[node] <= depth:
            return
        best_depth[node] = depth
        graph.setdefault(node, ())
        if depth == max_depth:
            return
        if not graph[node]:
            graph[node] = tuple(dict.fromkeys(repository.dependencies(node)))
        for child in graph[node]:
            visit(child, depth + 1)

    visit(root, ZERO_DEPTH)
    return graph
