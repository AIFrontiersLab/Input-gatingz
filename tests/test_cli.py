import json
import subprocess
import sys
import unittest


class CliTests(unittest.TestCase):
    def test_exit_status_and_streams(self):
        for args, code in [([], 1), (["README.md"], 0), (["missing"], 2)]:
            with self.subTest(args=args):
                result = subprocess.run(
                    [sys.executable, "-m", "rulemap", "examples/shop", *args],
                    capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, code)
                self.assertFalse(result.stdout if code == 2 else result.stderr)
                self.assertIsInstance(json.loads(result.stderr or result.stdout), dict)
