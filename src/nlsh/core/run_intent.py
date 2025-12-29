from __future__ import annotations

from nlsh.core.config import Settings
from nlsh.execute.fs_ops import copy_file, info_path, mkdir_path, move_file, trash_path
from nlsh.intents.fs import CopyIntent, InfoIntent, MkdirIntent, MoveIntent, TrashIntent


def run_fs_intent(intent, *, settings: Settings, dry_run: bool):
    if isinstance(intent, MoveIntent):
        return move_file(
            intent.src,
            intent.dst,
            sandbox_root=settings.sandbox_root,
            overwrite=intent.overwrite,
            dry_run=dry_run,
        )
    if isinstance(intent, CopyIntent):
        return copy_file(
            intent.src,
            intent.dst,
            sandbox_root=settings.sandbox_root,
            overwrite=intent.overwrite,
            dry_run=dry_run,
        )
    if isinstance(intent, TrashIntent):
        return trash_path(intent.path, sandbox_root=settings.sandbox_root, dry_run=dry_run)
    if isinstance(intent, MkdirIntent):
        return mkdir_path(
            intent.path,
            sandbox_root=settings.sandbox_root,
            parents=intent.parents,
            exist_ok=intent.exist_ok,
            dry_run=dry_run,
        )
    if isinstance(intent, InfoIntent):
        return info_path(intent.path, sandbox_root=settings.sandbox_root)
    raise TypeError(f"Unsupported intent type: {type(intent)}")
