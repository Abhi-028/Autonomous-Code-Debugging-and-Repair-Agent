"""CLI entrypoint for the Autonomous Code Debugging and Repair Agent."""

from pathlib import Path
from typing import Annotated

import typer

app = typer.Typer(
    name="debug-agent",
    help="Autonomous Code Debugging and Repair Agent CLI.",
    no_args_is_help=True,
)


@app.command()
def fix(
    file: Annotated[
        Path,
        typer.Option(..., "--file", help="Path to the buggy Python source file."),
    ],
    test: Annotated[
        Path,
        typer.Option(..., "--test", help="Path to the associated pytest/unittest file."),
    ],
    max_iters: Annotated[
        int,
        typer.Option("--max-iters", min=1, help="Maximum repair iterations."),
    ] = 5,
) -> None:
    """Analyze a failing Python file, generate a patch, and verify it in a Docker sandbox."""
    typer.echo(f"Target file: {file} | Test file: {test} | Max iters: {max_iters}")
    typer.echo("Repair pipeline is not yet implemented.")
    raise typer.Exit(code=1)


@app.command()
def analytics(
    logs: Annotated[
        Path,
        typer.Option("--logs", help="Path to the Parquet telemetry log store."),
    ] = Path("data/telemetry.parquet"),
    report: Annotated[
        str,
        typer.Option("--report", help="Analytics report type."),
    ] = "summary",
) -> None:
    """Run PySpark analytics on saved debugging telemetry."""
    typer.echo(f"Logs path: {logs} | Report: {report}")
    typer.echo("Analytics pipeline is not yet implemented.")
    raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
