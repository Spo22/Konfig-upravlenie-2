import argparse
from dataclasses import asdict
from pathlib import Path

import yaml

from .config import load_config
from .graph import TestRepository, build_graph
from .maven import MavenRepository
from .order import load_order


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("config.yaml"))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--show-config", action="store_true")
    mode.add_argument("--direct", action="store_true")
    mode.add_argument("--order", action="store_true")
    args = parser.parse_args()
    try:
        config = load_config(args.config)
        execute(args, config)
    except (ValueError, OSError, yaml.YAMLError) as error:
        parser.error(str(error))


def execute(args, config):
    if args.show_config:
        for key, value in asdict(config).items():
            print(f"{key}={value}")
        return
    repository = make_repository(args.config.parent, config)
    if args.direct:
        print("\n".join(repository.dependencies(config.package)))
        return
    graph = build_graph(config.package, repository, config.max_depth)
    if args.order:
        print("\n".join(load_order(graph, config.package)))
        return
    for node, children in graph.items():
        print(f"{node}: {', '.join(children) or '-'}")


def make_repository(directory, config):
    if config.test_mode:
        return TestRepository(directory / config.repository)
    return MavenRepository(config.repository)


if __name__ == "__main__":
    main()
