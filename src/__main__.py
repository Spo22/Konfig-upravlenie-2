import argparse
from dataclasses import asdict
from pathlib import Path

import yaml

from .config import load_config
from .maven import MavenRepository


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("config.yaml"))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--show-config", action="store_true")
    mode.add_argument("--direct", action="store_true")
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
    if config.test_mode:
        raise ValueError("Test graph support requires stage 3")
    repository = MavenRepository(config.repository)
    print("\n".join(repository.dependencies(config.package)))


if __name__ == "__main__":
    main()
