from __future__ import annotations

from pathlib import Path

import typer
from rich import print
from rich.table import Table

from nlsh.core.audit import write_audit
from nlsh.core.config import get_settings
from nlsh.core.run_intent import run_fs_intent
from nlsh.execute.fs_ops import copy_file, info_path, mkdir_path, move_file, trash_path
from nlsh.interpret.rules_fs import ParseError, parse_fs_nl

app = typer.Typer(add_completion=True, no_args_is_help=True)


def _render_result(title: str, ok: bool, message: str, details: dict) -> None:
    table = Table(title=title)
    table.add_column("ok")
    table.add_column("message")
    table.add_row(str(ok), message)
    print(table)
    if details:
        d = Table(title="details")
        d.add_column("key")
        d.add_column("value")
        for k, v in details.items():
            d.add_row(str(k), str(v))
        print(d)


@app.command()
def hello() -> None:
    print("nlsh is alive ✅")


@app.command()
def do(
    request: str = typer.Argument(
        ..., help="Natural language request, e.g. 'move a.txt to folder_2'"
    ),
    dry_run: bool = typer.Option(False, "--dry-run"),
) -> None:
    s = get_settings()
    try:
        intent = parse_fs_nl(request)
    except ParseError as e:
        print(f"[red]{e.message}[/red]")
        raise typer.Exit(code=2) from None

    res = run_fs_intent(intent, settings=s, dry_run=dry_run)
    write_audit(
        s.audit_log_path,
        {"action": "do", "request": request, "intent": intent, "dry_run": dry_run, "result": res},
    )
    _render_result("do", res.ok, res.message, res.details)
    raise typer.Exit(code=0 if res.ok else 1)


@app.command()
def move(
    src: Path,
    dst: Path,
    overwrite: bool = typer.Option(False, "--overwrite"),
    dry_run: bool = typer.Option(False, "--dry-run"),
) -> None:
    s = get_settings()
    res = move_file(src, dst, sandbox_root=s.sandbox_root, overwrite=overwrite, dry_run=dry_run)
    write_audit(
        s.audit_log_path,
        {
            "action": "move",
            "src": src,
            "dst": dst,
            "overwrite": overwrite,
            "dry_run": dry_run,
            "result": res,
        },
    )
    _render_result("move", res.ok, res.message, res.details)
    raise typer.Exit(code=0 if res.ok else 1)


@app.command()
def copy(
    src: Path,
    dst: Path,
    overwrite: bool = typer.Option(False, "--overwrite"),
    dry_run: bool = typer.Option(False, "--dry-run"),
) -> None:
    s = get_settings()
    res = copy_file(src, dst, sandbox_root=s.sandbox_root, overwrite=overwrite, dry_run=dry_run)
    write_audit(
        s.audit_log_path,
        {
            "action": "copy",
            "src": src,
            "dst": dst,
            "overwrite": overwrite,
            "dry_run": dry_run,
            "result": res,
        },
    )
    _render_result("copy", res.ok, res.message, res.details)
    raise typer.Exit(code=0 if res.ok else 1)


@app.command()
def trash(
    path: Path,
    dry_run: bool = typer.Option(False, "--dry-run"),
) -> None:
    s = get_settings()
    res = trash_path(path, sandbox_root=s.sandbox_root, dry_run=dry_run)
    write_audit(
        s.audit_log_path, {"action": "trash", "path": path, "dry_run": dry_run, "result": res}
    )
    _render_result("trash", res.ok, res.message, res.details)
    raise typer.Exit(code=0 if res.ok else 1)


@app.command()
def mkdir(
    path: Path,
    parents: bool = typer.Option(True, "--parents/--no-parents"),
    exist_ok: bool = typer.Option(True, "--exist-ok/--no-exist-ok"),
    dry_run: bool = typer.Option(False, "--dry-run"),
) -> None:
    s = get_settings()
    res = mkdir_path(
        path, sandbox_root=s.sandbox_root, parents=parents, exist_ok=exist_ok, dry_run=dry_run
    )
    write_audit(
        s.audit_log_path, {"action": "mkdir", "path": path, "dry_run": dry_run, "result": res}
    )
    _render_result("mkdir", res.ok, res.message, res.details)
    raise typer.Exit(code=0 if res.ok else 1)


@app.command()
def info(path: Path) -> None:
    s = get_settings()
    res = info_path(path, sandbox_root=s.sandbox_root)
    write_audit(s.audit_log_path, {"action": "info", "path": path, "result": res})
    _render_result("info", res.ok, res.message, res.details)
    raise typer.Exit(code=0 if res.ok else 1)


if __name__ == "__main__":
    app()
