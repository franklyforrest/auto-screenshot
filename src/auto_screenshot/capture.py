"""Screenshot capture using MSS."""

from pathlib import Path

import mss
import mss.tools

from .config import Region
from .grid_navigator import Position


class ScreenCapture:
    """High-performance screenshot capture using MSS."""

    def __init__(self, region: Region, output_dir: Path) -> None:
        self.region = region
        self.output_dir = output_dir
        self._sct: mss.mss | None = None

    def __enter__(self) -> "ScreenCapture":
        self._sct = mss.mss()
        self.output_dir.mkdir(parents=True, exist_ok=True)
        return self

    def __exit__(self, *args: object) -> None:
        if self._sct:
            self._sct.close()
            self._sct = None

    def capture(self, position: Position) -> Path:
        """
        Capture screenshot at the given grid position.

        Returns the path to the saved screenshot.
        """
        if self._sct is None:
            raise RuntimeError("ScreenCapture must be used as a context manager")

        filename = f"tile_{position.row}_{position.col}.png"
        filepath = self.output_dir / filename

        # Capture the region
        monitor = self.region.as_mss_monitor()
        sct_img = self._sct.grab(monitor)

        # Save to file
        mss.tools.to_png(sct_img.rgb, sct_img.size, output=str(filepath))

        return filepath


def capture_single(region: Region, output_path: Path) -> None:
    """Capture a single screenshot of a region."""
    with mss.mss() as sct:
        monitor = region.as_mss_monitor()
        sct_img = sct.grab(monitor)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        mss.tools.to_png(sct_img.rgb, sct_img.size, output=str(output_path))
