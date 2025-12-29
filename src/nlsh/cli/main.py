from __future__ import annotations

import typer
from rich import print

app = typer.Typer(add_completion=True, no_args_is_help=True)


@app.command()
def version() -> None:
    """Show version."""
    print("[bold]nlsh[/bold] v0.1.0")


@app.command()
def hello() -> None:
    """Sanity check command."""
    print("nlsh is alive ✅")


if __name__ == "__main__":
    app()
