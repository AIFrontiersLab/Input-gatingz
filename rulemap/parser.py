import re


def read_rules(path, source):
    if path.is_symlink():
        raise ValueError(f"{source} is a symbolic link")
    if not path.exists():
        return
    seen = set()
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.startswith("- "):
            continue
        key, _, value = line[2:].partition(":")
        if not re.fullmatch("[a-z][a-z0-9_-]*", key) or not value.strip():
            raise ValueError(f"{source}:{number} expected '- key: value'")
        if key in seen:
            raise ValueError(f"{source}:{number} repeated key {key}")
        seen.add(key)
        yield key, value.strip(), number
