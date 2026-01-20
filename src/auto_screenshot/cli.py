"""Typer CLI commands for auto-screenshot."""

import time
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.panel import Panel

from .config import CaptureConfig, Grid, Navigation, Region
from .grid_navigator import generate_boustrophedon_path, visualize_path
from .orchestrator import CaptureOrchestrator
from .region_selector import select_region


app = typer.Typer(
    name="auto-screenshot",
    help="Automated grid-based screenshot capture utility.",
    no_args_is_help=True,
)
console = Console()


def _countdown(seconds: int, message: str) -> None:
    """Display a countdown with a message."""
    console.print(f"\n[bold yellow]{message}[/bold yellow]")
    for i in range(seconds, 0, -1):
        console.print(f"  {i}...", end="\r")
        time.sleep(1)
    console.print("  Go!   \n")


@app.command()
def wizard(
    output: Annotated[
        Path,
        typer.Option(
            "--output",
            "-o",
            help="Output path for the configuration file",
        ),
    ] = Path("config.json"),
) -> None:
    """Interactive configuration wizard."""
    console.print(Panel("[bold]Auto-Screenshot Configuration Wizard[/bold]"))

    # Step 1: Region selection
    console.print("\n[bold]Step 1:[/bold] Select the capture region")
    console.print("A transparent overlay will appear. Click and drag to select the area.")
    console.print("Press ESC to cancel.")
    console.print("[dim]You'll have 3 seconds to switch to your target window.[/dim]\n")

    if not typer.confirm("Ready to select region?", default=True):
        raise typer.Abort()

    _countdown(3, "Overlay appearing in...")

    region = select_region()
    if region is None:
        console.print("[red]Region selection cancelled.[/red]")
        raise typer.Abort()

    console.print(
        f"[green]Selected region:[/green] "
        f"{region.width}x{region.height} at ({region.left}, {region.top})"
    )

    # Step 2: Grid dimensions
    console.print("\n[bold]Step 2:[/bold] Configure grid dimensions")
    columns = typer.prompt("Number of columns", type=int, default=5)
    rows = typer.prompt("Number of rows", type=int, default=5)

    if columns < 1 or rows < 1:
        console.print("[red]Grid dimensions must be at least 1x1[/red]")
        raise typer.Abort()

    grid = Grid(columns=columns, rows=rows)
    console.print(f"[green]Grid:[/green] {rows}x{columns} = {grid.total_tiles} tiles")

    # Step 3: Navigation settings
    console.print("\n[bold]Step 3:[/bold] Configure navigation")
    presses_per_move = typer.prompt(
        "Key presses per tile movement",
        type=int,
        default=1,
    )
    delay_between_presses = typer.prompt(
        "Delay between key presses (seconds)",
        type=float,
        default=0.1,
    )
    render_delay = typer.prompt(
        "Delay after movement before capture (seconds)",
        type=float,
        default=0.5,
    )

    navigation = Navigation(
        presses_per_move=presses_per_move,
        delay_between_presses=delay_between_presses,
    )

    # Create and save config
    config = CaptureConfig(
        region=region,
        grid=grid,
        navigation=navigation,
        render_delay=render_delay,
    )
    config.save(output)

    console.print(f"\n[bold green]Configuration saved to {output}[/bold green]")

    # Show preview
    console.print("\n[bold]Traversal pattern preview:[/bold]")
    path = generate_boustrophedon_path(grid)
    console.print(visualize_path(grid, path))


@app.command()
def capture(
    config: Annotated[
        Path,
        typer.Option(
            "--config",
            "-c",
            help="Path to configuration file",
            exists=True,
        ),
    ],
    output_dir: Annotated[
        Path,
        typer.Option(
            "--output-dir",
            "-o",
            help="Directory to save screenshots",
        ),
    ] = Path("./tiles"),
    dry_run: Annotated[
        bool,
        typer.Option(
            "--dry-run",
            help="Simulate capture without taking screenshots",
        ),
    ] = False,
    countdown: Annotated[
        int,
        typer.Option(
            "--countdown",
            help="Countdown seconds before starting",
        ),
    ] = 5,
) -> None:
    """Execute grid capture using a configuration file."""
    capture_config = CaptureConfig.load(config)

    orchestrator = CaptureOrchestrator(
        config=capture_config,
        output_dir=output_dir,
        dry_run=dry_run,
        console=console,
    )

    orchestrator.run(countdown=countdown)


@app.command()
def preview(
    config: Annotated[
        Path,
        typer.Option(
            "--config",
            "-c",
            help="Path to configuration file",
            exists=True,
        ),
    ],
) -> None:
    """Preview the traversal pattern without capturing."""
    capture_config = CaptureConfig.load(config)
    grid = capture_config.grid

    console.print(Panel("[bold]Traversal Pattern Preview[/bold]"))
    console.print(f"\n[bold]Grid:[/bold] {grid.rows} rows x {grid.columns} columns")
    console.print(f"[bold]Total tiles:[/bold] {grid.total_tiles}")
    console.print(f"\n[bold]Region:[/bold] {capture_config.region.width}x{capture_config.region.height}")
    console.print(f"[bold]Position:[/bold] ({capture_config.region.left}, {capture_config.region.top})")

    console.print("\n[bold]Navigation:[/bold]")
    nav = capture_config.navigation
    console.print(f"  Key presses per move: {nav.presses_per_move}")
    console.print(f"  Delay between presses: {nav.delay_between_presses}s")
    console.print(f"  Render delay: {capture_config.render_delay}s")

    console.print("\n[bold]Traversal pattern:[/bold]")
    path = generate_boustrophedon_path(grid)
    console.print(visualize_path(grid, path))

    console.print("\n[dim]Numbers show the capture order. Arrows show movement direction.[/dim]")


if __name__ == "__main__":
    app()
