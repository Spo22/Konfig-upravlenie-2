import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

import yaml

ZERO_DEPTH = 0
MAX_DEPTH = 250
COORDINATE = re.compile(r"[\w-]+(?:\.[\w-]+)*:[\w.-]+:[\w.-]+", re.ASCII)
LETTER = re.compile(r"[A-Z]")


@dataclass(frozen=True)
class Config:
    package: str
    repository: str
    test_mode: bool
    ascii_tree: bool
    max_depth: int


def read_yaml(path):
    return yaml.safe_load(path.read_text(encoding="utf-8-sig"))


def load_config(path):
    data = read_yaml(path)
    fields = Config.__annotations__
    if not isinstance(data, dict) or data.keys() != fields.keys():
        raise ValueError(f"Expected YAML keys: {', '.join(fields)}")
    for key, kind in fields.items():
        if type(data[key]) is not kind:
            raise ValueError(f"{key}: expected {kind.__name__}")
    config = Config(**data)
    validate(config, path.parent)
    return config


def validate(config, directory):
    pattern = LETTER if config.test_mode else COORDINATE
    if not pattern.fullmatch(config.package):
        raise ValueError("package: expected A-Z or group:artifact:version")
    if not ZERO_DEPTH <= config.max_depth <= MAX_DEPTH:
        raise ValueError(f"max_depth: expected {ZERO_DEPTH}..{MAX_DEPTH}")
    if config.test_mode:
        graph_file = directory / config.repository
        if not config.repository or not graph_file.is_file():
            raise ValueError("repository: expected a graph file")
        return
    validate_url(config.repository)


def validate_url(repository):
    url = urlsplit(repository)
    if url.scheme not in {"http", "https"} or not url.hostname:
        raise ValueError("repository: expected an HTTP(S) repository URL")
    if url.query or url.fragment:
        raise ValueError("repository: URL must have no query or fragment")
