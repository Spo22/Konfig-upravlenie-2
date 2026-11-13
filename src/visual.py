import subprocess
import webbrowser

from .config import ZERO_DEPTH

RENDER_TIMEOUT = 60


def ascii_tree(graph, root, max_depth):
    lines = [root]
    seen = {root}

    def visit(node, prefix, active, depth):
        if depth == max_depth:
            return
        children = graph[node]
        for index, child in enumerate(children, start=1):
            last = index == len(children)
            branch = "`-- " if last else "|-- "
            suffix = ""
            if child in active:
                suffix = " [cycle]"
            elif child in seen:
                suffix = " [shared]"
            lines.append(f"{prefix}{branch}{child}{suffix}")
            seen.add(child)
            if child not in active:
                padding = "    " if last else "|   "
                visit(child, prefix + padding, active | {child}, depth + 1)

    visit(root, "", {root}, ZERO_DEPTH)
    return "\n".join(lines)


def plantuml(graph):
    aliases = {node: f"n{index}" for index, node in enumerate(graph)}
    lines = ["@startuml", "skinparam linetype ortho"]
    for node, alias in aliases.items():
        lines.append(f'rectangle "{node}" as {alias}')
    for node, children in graph.items():
        for child in children:
            lines.append(f"{aliases[node]} --> {aliases[child]}")
    return "\n".join([*lines, "@enduml", ""])


def render_svg(path, jar):
    command = ["java", "-jar", str(jar.resolve()), "-tsvg", "-pipe"]
    try:
        result = subprocess.run(
            command, input=path.read_bytes(), capture_output=True,
            timeout=RENDER_TIMEOUT, check=True,
        )
    except subprocess.SubprocessError as error:
        raise RuntimeError(f"PlantUML rendering failed: {error}") from error
    if b"<svg" not in result.stdout:
        raise RuntimeError("PlantUML returned no SVG")
    image = path.with_suffix(".svg")
    image.write_bytes(result.stdout)
    return image


def save_diagram(graph, path, jar, show):
    if path.suffix.lower() != ".puml":
        raise ValueError("--output must end in .puml")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(plantuml(graph), encoding="utf-8")
    print(path)
    if jar:
        image = render_svg(path, jar)
        print(image)
        if show and not webbrowser.open(image.resolve().as_uri()):
            raise RuntimeError(f"Open the SVG manually: {image}")
