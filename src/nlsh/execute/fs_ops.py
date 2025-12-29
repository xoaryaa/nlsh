from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

from send2trash import send2trash

from nlsh.policy.engine import ensure_within_root


@dataclass(frozen=True)
class OpResult:
    ok: bool
    message: str
    details: dict


def _resolve_in_sandbox(p: Path, sandbox_root: Path) -> Path:
    # Treat relative paths as relative to sandbox_root
    candidate = p if p.is_absolute() else (sandbox_root / p)
    return ensure_within_root(candidate, sandbox_root)


def move_file(
    src: Path, dst: Path, *, sandbox_root: Path, overwrite: bool, dry_run: bool
) -> OpResult:
    src_p = _resolve_in_sandbox(src, sandbox_root)
    dst_p = _resolve_in_sandbox(dst, sandbox_root)

    if not src_p.exists():
        return OpResult(False, f"Source not found: {src_p}", {"src": str(src_p), "dst": str(dst_p)})

    # If dst is a directory, move into it with same name
    if dst_p.exists() and dst_p.is_dir():
        dst_p = dst_p / src_p.name

    if dst_p.exists() and not overwrite:
        return OpResult(
            False, f"Destination exists (use --overwrite): {dst_p}", {"dst": str(dst_p)}
        )

    if dry_run:
        return OpResult(True, "DRY-RUN: would move", {"src": str(src_p), "dst": str(dst_p)})

    dst_p.parent.mkdir(parents=True, exist_ok=True)
    if dst_p.exists() and overwrite:
        if dst_p.is_dir():
            shutil.rmtree(dst_p)
        else:
            dst_p.unlink()

    final = shutil.move(str(src_p), str(dst_p))
    return OpResult(True, "Moved", {"src": str(src_p), "dst": str(Path(final))})


def copy_file(
    src: Path, dst: Path, *, sandbox_root: Path, overwrite: bool, dry_run: bool
) -> OpResult:
    src_p = _resolve_in_sandbox(src, sandbox_root)
    dst_p = _resolve_in_sandbox(dst, sandbox_root)

    if not src_p.exists():
        return OpResult(False, f"Source not found: {src_p}", {"src": str(src_p)})

    if dst_p.exists() and dst_p.is_dir():
        dst_p = dst_p / src_p.name

    if dst_p.exists() and not overwrite:
        return OpResult(
            False, f"Destination exists (use --overwrite): {dst_p}", {"dst": str(dst_p)}
        )

    if dry_run:
        return OpResult(True, "DRY-RUN: would copy", {"src": str(src_p), "dst": str(dst_p)})

    dst_p.parent.mkdir(parents=True, exist_ok=True)
    if dst_p.exists() and overwrite:
        if dst_p.is_dir():
            shutil.rmtree(dst_p)
        else:
            dst_p.unlink()

    shutil.copy2(src_p, dst_p)
    return OpResult(True, "Copied", {"src": str(src_p), "dst": str(dst_p)})


def trash_path(path: Path, *, sandbox_root: Path, dry_run: bool) -> OpResult:
    p = _resolve_in_sandbox(path, sandbox_root)

    if not p.exists():
        return OpResult(False, f"Not found: {p}", {"path": str(p)})

    if dry_run:
        return OpResult(True, "DRY-RUN: would move to trash", {"path": str(p)})

    send2trash(str(p))
    return OpResult(True, "Trashed", {"path": str(p)})


def mkdir_path(
    path: Path, *, sandbox_root: Path, parents: bool, exist_ok: bool, dry_run: bool
) -> OpResult:
    p = _resolve_in_sandbox(path, sandbox_root)

    if dry_run:
        return OpResult(
            True, "DRY-RUN: would mkdir", {"path": str(p), "parents": parents, "exist_ok": exist_ok}
        )

    p.mkdir(parents=parents, exist_ok=exist_ok)
    return OpResult(True, "Created directory", {"path": str(p)})


def info_path(path: Path, *, sandbox_root: Path) -> OpResult:
    p = _resolve_in_sandbox(path, sandbox_root)

    if not p.exists():
        return OpResult(False, f"Not found: {p}", {"path": str(p)})

    stat = p.stat()
    return OpResult(
        True,
        "Info",
        {
            "path": str(p),
            "is_dir": p.is_dir(),
            "size": stat.st_size,
            "modified": stat.st_mtime,
        },
    )
