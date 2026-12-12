import json
from pathlib import Path
import unittest

from rulemap import resolve

POLICY = json.loads(Path("policy.json").read_text())


class ResolutionTests(unittest.TestCase):
    def test_snapshots(self):
        for case in ("cart", "web"):
            with self.subTest(case=case):
                expected = json.loads(Path(f"examples/{case}.json").read_text())
                actual = resolve("examples/shop", {"input": expected["target"]}, POLICY)
                self.assertEqual(expected, actual)

    def test_block_before_path_access(self):
        for value in ("", "  ", None, 0, False, []):
            with self.subTest(value=value):
                result = resolve("nonexistent", {"input": value}, POLICY)
                self.assertEqual(result["decision"], "block")

    def test_invalid_target(self):
        for value in ("/etc", "../demo.py", "services", "missing"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                resolve("examples/shop", {"input": value}, POLICY)

    def test_root_only(self):
        result = resolve("examples/shop", {"input": "README.md"}, POLICY)
        self.assertEqual(result["overrides"], [])
        self.assertEqual(result["rules"]["review"]["value"], "platform")
