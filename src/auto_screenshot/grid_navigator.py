"""Boustrophedon (snake) pattern generation for grid traversal."""

from dataclasses import dataclass
from enum import Enum
from typing import Iterator

from .config import Grid


class Direction(Enum):
    """Movement direction."""

    UP = "up"
    DOWN = "down"
    LEFT = "left"
    RIGHT = "right"


@dataclass(frozen=True)
class Position:
    """Grid position (0-indexed)."""

    row: int
    col: int

    def __str__(self) -> str:
        return f"({self.row}, {self.col})"


@dataclass
class Move:
    """A single move from one position to another."""

    from_pos: Position
    to_pos: Position
    direction: Direction

    @property
    def key(self) -> str:
        """Return the key name for this direction."""
        return self.direction.value


def generate_boustrophedon_path(grid: Grid) -> list[Position]:
    """
    Generate a boustrophedon (snake) traversal path for the grid.

    For a 3x5 grid:
    (0,0) → (0,1) → (0,2) → (0,3) → (0,4)
                                      ↓
    (1,4) ← (1,3) ← (1,2) ← (1,1) ← (1,0)
      ↓
    (2,0) → (2,1) → (2,2) → (2,3) → (2,4)

    Returns list of positions in traversal order.
    """
    path: list[Position] = []

    for row in range(grid.rows):
        if row % 2 == 0:
            # Even rows: left to right
            for col in range(grid.columns):
                path.append(Position(row, col))
        else:
            # Odd rows: right to left
            for col in range(grid.columns - 1, -1, -1):
                path.append(Position(row, col))

    return path


def generate_moves(path: list[Position]) -> Iterator[Move]:
    """
    Generate moves between consecutive positions in a path.

    Yields Move objects describing each transition.
    """
    for i in range(len(path) - 1):
        from_pos = path[i]
        to_pos = path[i + 1]

        # Determine direction
        row_diff = to_pos.row - from_pos.row
        col_diff = to_pos.col - from_pos.col

        # Validate this is a single-step orthogonal move
        if row_diff == 1 and col_diff == 0:
            direction = Direction.DOWN
        elif row_diff == -1 and col_diff == 0:
            direction = Direction.UP
        elif col_diff == 1 and row_diff == 0:
            direction = Direction.RIGHT
        elif col_diff == -1 and row_diff == 0:
            direction = Direction.LEFT
        else:
            raise ValueError(f"Invalid move from {from_pos} to {to_pos}")

        yield Move(from_pos, to_pos, direction)


def visualize_path(grid: Grid, path: list[Position]) -> str:
    """
    Create ASCII visualization of the traversal path.

    Returns a string showing the path with arrows.
    """
    # Create grid of position numbers and path index lookup
    pos_to_num = {pos: i + 1 for i, pos in enumerate(path)}
    pos_to_idx = {pos: i for i, pos in enumerate(path)}
    max_num_width = len(str(len(path)))

    lines: list[str] = []

    for row in range(grid.rows):
        row_cells: list[str] = []
        row_arrows: list[str] = []

        for col in range(grid.columns):
            pos = Position(row, col)
            num = pos_to_num[pos]
            row_cells.append(f"{num:>{max_num_width}}")

            # Add horizontal arrow between this cell and the next column
            if col < grid.columns - 1:
                left_pos = Position(row, col)
                right_pos = Position(row, col + 1)
                left_idx = pos_to_idx[left_pos]
                right_idx = pos_to_idx[right_pos]

                # Check if there's a direct path transition between these cells
                if left_idx + 1 == right_idx:
                    # Path goes left to right
                    row_arrows.append(" → ")
                elif right_idx + 1 == left_idx:
                    # Path goes right to left
                    row_arrows.append(" ← ")
                else:
                    row_arrows.append("   ")

        # Build the row string
        cell_line = ""
        for i, cell in enumerate(row_cells):
            cell_line += cell
            if i < len(row_arrows):
                cell_line += row_arrows[i]
        lines.append(cell_line)

        # Add vertical arrows between rows
        if row < grid.rows - 1:
            arrow_line = ""
            for col in range(grid.columns):
                pos = Position(row, col)
                current_idx = pos_to_idx[pos]
                if current_idx < len(path) - 1:
                    next_pos = path[current_idx + 1]
                    if next_pos.row == row + 1 and next_pos.col == col:
                        arrow_line += " " * (max_num_width // 2) + "↓" + " " * (
                            max_num_width - max_num_width // 2 - 1
                        )
                    else:
                        arrow_line += " " * max_num_width
                else:
                    arrow_line += " " * max_num_width

                if col < grid.columns - 1:
                    arrow_line += "   "

            lines.append(arrow_line)

    return "\n".join(lines)
