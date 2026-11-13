from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import yaml

from src.config import load_config

VALID = {
    "package": "example:demo:1",
    "repository": "https://repo.example.invalid",
    "test_mode": False,
    "ascii_tree": True,
    "max_depth": 3,
}
INVALID = {
    "package": "demo",
    "repository": "file:///tmp",
    "test_mode": "false",
    "ascii_tree": 1,
    "max_depth": -1,
}


class ConfigTests(TestCase):
    def test_valid_configuration(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "config.yaml"
            path.write_text(yaml.safe_dump(VALID), encoding="utf-8")
            self.assertEqual(load_config(path).package, VALID["package"])

    def test_invalid_configuration_fields(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "config.yaml"
            for key, value in INVALID.items():
                with self.subTest(key=key):
                    data = dict(VALID)
                    data[key] = value
                    path.write_text(yaml.safe_dump(data), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, key):
                        load_config(path)
