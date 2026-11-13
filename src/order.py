def load_order(graph, root):
    ordered = []
    active = set()
    finished = set()

    def visit(node):
        if node in finished:
            return
        if node in active:
            raise ValueError(f"No load order: cycle reaches {node}")
        active.add(node)
        for child in graph[node]:
            visit(child)
        active.remove(node)
        finished.add(node)
        if node != root:
            ordered.append(node)

    visit(root)
    return ordered
