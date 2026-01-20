"""Main workflow coordinator for grid capture."""

import time
from pathlib import Path

import pyautogui
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskID

from .config import CaptureConfig
from .capture import ScreenCapture
from .grid_navigator import (
    Direction,
    Position,
    generate_boustrophedon_path,
    generate_moves,
)


# Enable PyAutoGUI failsafe (move mouse to corner to abort)
pyautogui.FAILSAFE = True


class CaptureOrchestrator:
    """Coordinates the grid capture workflow."""

    def __init__(
        self,
        config: CaptureConfig,
        output_dir: Path,
        dry_run: bool = False,
        console: Console | None = None,
    ) -> None:
        self.config = config
        self.output_dir = output_dir
        self.dry_run = dry_run
        self.console = console or Console()
        self._interrupted = False

    def _get_key_for_direction(self, direction: Direction) -> str:
        """Map direction to configured key."""
        nav = self.config.navigation
        match direction:
            case Direction.UP:
                return nav.key_up
            case Direction.DOWN:
                return nav.key_down
            case Direction.LEFT:
                return nav.key_left
            case Direction.RIGHT:
                return nav.key_right

    def _press_key(self, key: str, times: int) -> None:
        """Press a key multiple times with configured delay."""
        delay = self.config.navigation.delay_between_presses
        for i in range(times):
            if not self.dry_run:
                pyautogui.press(key)
            if i < times - 1:
                time.sleep(delay)

    def _navigate(self, direction: Direction) -> None:
        """Navigate in the given direction."""
        key = self._get_key_for_direction(direction)
        presses = self.config.navigation.presses_per_move
        self._press_key(key, presses)

    def _countdown(self, seconds: int = 5) -> None:
        """Display countdown before starting capture."""
        self.console.print(
            f"\n[bold yellow]Starting capture in {seconds} seconds...[/bold yellow]"
        )
        self.console.print("[dim]Focus the target window now![/dim]")
        self.console.print("[dim]Move mouse to corner to abort (failsafe)[/dim]\n")

        for i in range(seconds, 0, -1):
            self.console.print(f"  {i}...", end="\r")
            time.sleep(1)
        self.console.print("  Go!   ")

    def run(self, countdown: int = 5) -> list[Path]:
        """
        Execute the capture workflow.

        Returns list of captured screenshot paths.
        """
        path = generate_boustrophedon_path(self.config.grid)
        moves = list(generate_moves(path))
        total_tiles = self.config.grid.total_tiles
        captured_files: list[Path] = []

        self.console.print(f"\n[bold]Grid:[/bold] {self.config.grid.rows}x{self.config.grid.columns}")
        self.console.print(f"[bold]Total tiles:[/bold] {total_tiles}")
        self.console.print(f"[bold]Output:[/bold] {self.output_dir}")

        if self.dry_run:
            self.console.print("\n[bold yellow]DRY RUN MODE - No screenshots will be taken[/bold yellow]")

        # Countdown
        self._countdown(countdown)

        try:
            with ScreenCapture(self.config.region, self.output_dir) as capture:
                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    BarColumn(),
                    TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                    console=self.console,
                ) as progress:
                    task = progress.add_task("Capturing tiles...", total=total_tiles)

                    # Capture first tile at starting position
                    first_pos = path[0]
                    if self.dry_run:
                        self.console.print(f"  [dim]Would capture {first_pos}[/dim]")
                    else:
                        filepath = capture.capture(first_pos)
                        captured_files.append(filepath)
                    progress.update(task, advance=1)

                    # Navigate and capture remaining tiles
                    for move in moves:
                        if self._interrupted:
                            break

                        # Navigate to next position
                        self._navigate(move.direction)

                        # Wait for render
                        time.sleep(self.config.render_delay)

                        # Capture
                        if self.dry_run:
                            self.console.print(
                                f"  [dim]Would capture {move.to_pos} "
                                f"(moved {move.direction.value})[/dim]"
                            )
                        else:
                            filepath = capture.capture(move.to_pos)
                            captured_files.append(filepath)

                        progress.update(task, advance=1)

        except KeyboardInterrupt:
            self.console.print("\n[bold red]Capture interrupted by user[/bold red]")
            self._interrupted = True
        except pyautogui.FailSafeException:
            self.console.print(
                "\n[bold red]Capture aborted (failsafe triggered - mouse moved to corner)[/bold red]"
            )
            self._interrupted = True

        # Summary
        if not self._interrupted:
            if self.dry_run:
                self.console.print(
                    f"\n[bold green]Dry run complete![/bold green] "
                    f"Would have captured {total_tiles} tiles."
                )
            else:
                self.console.print(
                    f"\n[bold green]Capture complete![/bold green] "
                    f"Saved {len(captured_files)} tiles to {self.output_dir}"
                )

        return captured_files
