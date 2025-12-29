from __future__ import annotations

from pathlib import Path


class PolicyError(ValueError):
    pass


def ensure_within_root(path: Path, root: Path) -> Path:
    p = path.expanduser().resolve()
    r = root.expanduser().resolve()

    # root itself is allowed
    try:
        p.relative_to(r)
    except ValueError as e:
        raise PolicyError(f"Path escapes sandbox root: {p} (root={r})") from e
    return p
