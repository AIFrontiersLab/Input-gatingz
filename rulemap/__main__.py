import argparse
import json
from pathlib import Path
import sys

from . import resolve


def main():
    parser = argparse.ArgumentParser(description="Trace applicable repository rules")
    parser.add_argument("root", type=Path)
    parser.add_argument("target", nargs="?", help="file relative to root")
    args = parser.parse_args()
    policy = Path(__file__).resolve().parents[1] / "policy.json"
    try:
        result = resolve(args.root, {"input": args.target}, json.loads(policy.read_text()))
    except (OSError, ValueError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return int(result["decision"] == "block")


if __name__ == "__main__":
    sys.exit(main())
