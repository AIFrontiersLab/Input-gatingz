import argparse
import json
from pathlib import Path
import sys

from . import resolve


def effective_rules(root, target, policy):
    result = resolve(root, {"input": target}, policy)
    if result["decision"] == "block":
        raise ValueError(f"blocked target: {target!r}")
    return result["rules"]


def compare(root, left, right, policy):
    a = effective_rules(root, left, policy)
    b = effective_rules(root, right, policy)
    return {
        key: {"left": a.get(key), "right": b.get(key)}
        for key in sorted(a.keys() | b.keys())
        if a.get(key) != b.get(key)
    }


def main():
    parser = argparse.ArgumentParser(description="Compare effective repository rules")
    parser.add_argument("root", type=Path)
    parser.add_argument("left")
    parser.add_argument("right")
    args = parser.parse_args()
    policy = Path(__file__).resolve().parents[1] / "policy.json"
    try:
        diff = compare(args.root, args.left, args.right, json.loads(policy.read_text()))
    except (OSError, ValueError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 2
    print(json.dumps(diff, indent=2, sort_keys=True))
    return int(bool(diff))


if __name__ == "__main__":
    sys.exit(main())
