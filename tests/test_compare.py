import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SHOP = ROOT / "examples/shop"
CART = "services/cart/pricing.py"
WEB = "web/cart.js"


class CompareTests(unittest.TestCase):
    def cli(self, left, right, root=SHOP):
        return subprocess.run(
            [sys.executable, "-m", "rulemap.compare", str(root), left, right],
            cwd=ROOT, capture_output=True, text=True,
        )

    def test_same(self):
        result = self.cli(CART, CART)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "{}\n")
        self.assertEqual(result.stderr, "")

    def test_different(self):
        cart = json.loads((ROOT / "examples/cart.json").read_text())["rules"]
        web = json.loads((ROOT / "examples/web.json").read_text())["rules"]
        expected = {
            key: {"left": cart[key], "right": web.get(key)}
            for key in ("format", "review", "test", "trace")
        }
        result = self.cli(CART, WEB)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, json.dumps(expected, indent=2, sort_keys=True) + "\n")
        self.assertEqual(result.stderr, "")
        reverse = json.loads(self.cli(WEB, CART).stdout)
        self.assertEqual(reverse["trace"], {"left": None, "right": cart["trace"]})

    def test_provenance_only(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "sub").mkdir()
            for folder in (root, root / "sub"):
                shutil.copyfile(SHOP / "AGENTS.md", folder / "AGENTS.md")
                (folder / "file.py").touch()
            result = self.cli("file.py", "sub/file.py", root)
            self.assertEqual(result.returncode, 1)
            review = json.loads(result.stdout)["review"]
            self.assertEqual(review["left"]["value"], review["right"]["value"])
            self.assertEqual(review["left"]["source"], "AGENTS.md")
            self.assertEqual(review["right"]["source"], "sub/AGENTS.md")

    def test_invalid(self):
        for left, right in (("", WEB), (CART, "missing"), ("../demo.py", WEB), (CART, "services")):
            with self.subTest(left=left, right=right):
                result = self.cli(left, right)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("error", json.loads(result.stderr))


if __name__ == "__main__":
    unittest.main()
