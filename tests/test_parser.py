from pathlib import Path
import tempfile
import unittest

from rulemap.parser import read_rules
from rulemap.paths import ancestors


class ParserTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.file = self.root / "AGENTS.md"

    def parse(self, text):
        self.file.write_text(text)
        return list(read_rules(self.file, self.file.name))

    def test_colons(self):
        self.assertEqual(self.parse("# Title\n- tag: a:b"), [("tag", "a:b", 2)])

    def test_missing(self):
        self.assertEqual(list(read_rules(self.file, self.file.name)), [])

    def test_malformed(self):
        for line in ("- bad key: value", "- x: ", "- key", "- x: 1\n- x: 2"):
            with self.subTest(line=line), self.assertRaises(ValueError):
                self.parse(line)

    def test_symlink(self):
        self.file.symlink_to(self.root / "missing")
        with self.assertRaises(ValueError):
            list(read_rules(self.file, self.file.name))
        with self.assertRaises(ValueError):
            ancestors(self.root, "AGENTS.md")
