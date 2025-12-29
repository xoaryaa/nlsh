from __future__ import annotations

from pathlib import Path

from nlsh.execute.fs_ops import copy_file, mkdir_path, move_file
from nlsh.policy.engine import PolicyError


def test_move_and_copy_within_sandbox(tmp_path: Path) -> None:
    sandbox = tmp_path / "sandbox"
    sandbox.mkdir()

    (sandbox / "a").write_text("hi", encoding="utf-8")

    res = copy_file(Path("a"), Path("b"), sandbox_root=sandbox, overwrite=False, dry_run=False)
    assert res.ok
    assert (sandbox / "b").read_text(encoding="utf-8") == "hi"

    res2 = move_file(Path("a"), Path("moved"), sandbox_root=sandbox, overwrite=False, dry_run=False)
    assert res2.ok
    assert not (sandbox / "a").exists()
    assert (sandbox / "moved").exists()


def test_sandbox_escape_blocked(tmp_path: Path) -> None:
    sandbox = tmp_path / "sandbox"
    sandbox.mkdir()

    outside = tmp_path / "outside.txt"
    outside.write_text("nope", encoding="utf-8")

    # Try to copy from outside using absolute path -> should be blocked by policy
    try:
        copy_file(outside, Path("x"), sandbox_root=sandbox, overwrite=False, dry_run=True)
        # assert False, "expected PolicyError"
        raise AssertionError("expected PolicyError")

    except PolicyError:
        pass


def test_mkdir(tmp_path: Path) -> None:
    sandbox = tmp_path / "sandbox"
    sandbox.mkdir()

    res = mkdir_path(
        Path("newdir"), sandbox_root=sandbox, parents=True, exist_ok=True, dry_run=False
    )
    assert res.ok
    assert (sandbox / "newdir").is_dir()
