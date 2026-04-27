from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer
import uvicorn

app = typer.Typer(
    name="agent-council",
    help="Multi-agent consensus framework — Producer/Validator architecture.",
    add_completion=False,
)


@app.command()
def serve(
    config: Path = typer.Option(
        ..., "--config", "-c", help="Path to a mission config YAML file.", exists=True
    ),
    port: int = typer.Option(8000, "--port", "-p", help="Port to listen on."),
    host: str = typer.Option("127.0.0.1", "--host", help="Host to bind."),
    reload: bool = typer.Option(False, "--reload", help="Auto-reload on code changes (dev)."),
) -> None:
    """Start the Agent Council server and dashboard."""
    import os

    os.environ["AC_CONFIG_PATH"] = str(config.resolve())
    typer.echo(f"Starting Agent Council server on http://{host}:{port}")
    typer.echo(f"Config: {config}")
    typer.echo("Open http://127.0.0.1:8000 in your browser to access the dashboard.")
    uvicorn.run(
        "agent_council.server.app:app",
        host=host,
        port=port,
        reload=reload,
    )


@app.command("examples")
def list_examples(
    examples_dir: Optional[Path] = typer.Argument(
        None, help="Path to examples directory (defaults to bundled examples)."
    ),
) -> None:
    """List available example configs."""
    base = examples_dir or Path(__file__).parent.parent.parent.parent / "examples"
    if not base.exists():
        typer.echo(f"Examples directory not found: {base}", err=True)
        raise typer.Exit(1)

    examples = sorted(base.iterdir())
    if not examples:
        typer.echo("No examples found.")
        return

    typer.echo("Available examples:\n")
    for ex in examples:
        cfg = ex / "config.yaml"
        if cfg.exists():
            import yaml

            meta = yaml.safe_load(cfg.read_text())
            typer.echo(f"  {ex.name:30s}  {meta.get('description', '')}")
    typer.echo(f"\nRun: agent-council serve --config examples/<name>/config.yaml")


if __name__ == "__main__":
    app()
