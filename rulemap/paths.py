from pathlib import Path


def ancestors(root, target):
    """Yield directories along a verified repository-relative file path."""
    path = Path(target)
    if path.is_absolute() or ".." in path.parts or not path.parts:
        raise ValueError("expected a relative file path without '..'")
    current = root
    folders = [root]
    for part in path.parts:
        current /= part
        if current.is_symlink():
            raise ValueError("symbolic links are unsupported")
        folders.append(current)
    if not current.is_file():
        raise ValueError("target must be an existing file")
    return folders[:-1]
