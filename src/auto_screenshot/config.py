"""Configuration dataclasses and JSON persistence."""

from dataclasses import dataclass, field, asdict
from pathlib import Path
import json
from typing import Self


@dataclass
class Region:
    """Screen region to capture."""

    left: int
    top: int
    width: int
    height: int

    @property
    def right(self) -> int:
        return self.left + self.width

    @property
    def bottom(self) -> int:
        return self.top + self.height

    def as_mss_monitor(self) -> dict[str, int]:
        """Return region as MSS monitor dict."""
        return {
            "left": self.left,
            "top": self.top,
            "width": self.width,
            "height": self.height,
        }


@dataclass
class Grid:
    """Grid dimensions for capture."""

    columns: int
    rows: int

    def __post_init__(self) -> None:
        if self.columns < 1 or self.rows < 1:
            raise ValueError("Grid dimensions must be at least 1x1")

    @property
    def total_tiles(self) -> int:
        return self.columns * self.rows


@dataclass
class Navigation:
    """Keyboard navigation settings."""

    key_up: str = "up"
    key_down: str = "down"
    key_left: str = "left"
    key_right: str = "right"
    presses_per_move: int = 1
    delay_between_presses: float = 0.1

    def __post_init__(self) -> None:
        if self.presses_per_move < 1:
            raise ValueError("presses_per_move must be at least 1")
        if self.delay_between_presses < 0:
            raise ValueError("delay_between_presses must be non-negative")


@dataclass
class CaptureConfig:
    """Complete configuration for a capture session."""

    region: Region
    grid: Grid
    navigation: Navigation = field(default_factory=Navigation)
    render_delay: float = 0.5

    def __post_init__(self) -> None:
        if self.render_delay < 0:
            raise ValueError("render_delay must be non-negative")

    def save(self, path: Path) -> None:
        """Save configuration to JSON file."""
        data = {
            "region": asdict(self.region),
            "grid": asdict(self.grid),
            "navigation": asdict(self.navigation),
            "render_delay": self.render_delay,
        }
        path.write_text(json.dumps(data, indent=2))

    @classmethod
    def load(cls, path: Path) -> Self:
        """Load configuration from JSON file."""
        data = json.loads(path.read_text())
        return cls(
            region=Region(**data["region"]),
            grid=Grid(**data["grid"]),
            navigation=Navigation(**data.get("navigation", {})),
            render_delay=data.get("render_delay", 0.5),
        )
