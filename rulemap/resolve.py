from pathlib import Path

from demo import decide
from .parser import read_rules
from .paths import ancestors


def resolve(root, request, policy):
    gate = decide(request, policy)
    if gate["decision"] == "block":
        return gate
    root = Path(root).resolve(strict=True)
    rules, changes = {}, []
    for folder in ancestors(root, request["input"]):
        file = folder / "AGENTS.md"
        source = file.relative_to(root).as_posix()
        for key, value, line in read_rules(file, source):
            entry = {"value": value, "source": source, "line": line}
            if key in rules:
                changes.append({"key": key, "before": rules[key], "after": entry})
            rules[key] = entry
    return {**gate, "target": request["input"], "rules": rules, "overrides": changes}
