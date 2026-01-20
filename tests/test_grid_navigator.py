"""Tests for the boustrophedon grid navigation algorithm."""

import pytest

from auto_screenshot.config import Grid
from auto_screenshot.grid_navigator import (
    Direction,
    Move,
    Position,
    generate_boustrophedon_path,
    generate_moves,
    visualize_path,
)


class TestPosition:
    def test_position_creation(self) -> None:
        pos = Position(row=2, col=3)
        assert pos.row == 2
        assert pos.col == 3

    def test_position_str(self) -> None:
        pos = Position(row=1, col=4)
        assert str(pos) == "(1, 4)"

    def test_position_equality(self) -> None:
        pos1 = Position(row=0, col=0)
        pos2 = Position(row=0, col=0)
        assert pos1 == pos2

    def test_position_hashable(self) -> None:
        pos1 = Position(row=0, col=0)
        pos2 = Position(row=0, col=1)
        positions = {pos1, pos2}
        assert len(positions) == 2


class TestBoustrophedonPath:
    def test_single_cell_grid(self) -> None:
        grid = Grid(columns=1, rows=1)
        path = generate_boustrophedon_path(grid)
        assert path == [Position(0, 0)]

    def test_single_row(self) -> None:
        grid = Grid(columns=5, rows=1)
        path = generate_boustrophedon_path(grid)
        expected = [Position(0, i) for i in range(5)]
        assert path == expected

    def test_single_column(self) -> None:
        grid = Grid(columns=1, rows=5)
        path = generate_boustrophedon_path(grid)
        expected = [Position(i, 0) for i in range(5)]
        assert path == expected

    def test_2x2_grid(self) -> None:
        grid = Grid(columns=2, rows=2)
        path = generate_boustrophedon_path(grid)
        expected = [
            Position(0, 0),  # Row 0: left to right
            Position(0, 1),
            Position(1, 1),  # Row 1: right to left
            Position(1, 0),
        ]
        assert path == expected

    def test_3x3_grid(self) -> None:
        grid = Grid(columns=3, rows=3)
        path = generate_boustrophedon_path(grid)
        expected = [
            # Row 0: left to right
            Position(0, 0),
            Position(0, 1),
            Position(0, 2),
            # Row 1: right to left
            Position(1, 2),
            Position(1, 1),
            Position(1, 0),
            # Row 2: left to right
            Position(2, 0),
            Position(2, 1),
            Position(2, 2),
        ]
        assert path == expected

    def test_3x5_grid(self) -> None:
        """Test the example from the docstring."""
        grid = Grid(columns=5, rows=3)
        path = generate_boustrophedon_path(grid)

        # First row: 0,0 -> 0,4
        assert path[0:5] == [Position(0, i) for i in range(5)]

        # Second row: 1,4 -> 1,0
        assert path[5:10] == [Position(1, i) for i in range(4, -1, -1)]

        # Third row: 2,0 -> 2,4
        assert path[10:15] == [Position(2, i) for i in range(5)]

    def test_path_covers_all_cells(self) -> None:
        grid = Grid(columns=7, rows=4)
        path = generate_boustrophedon_path(grid)

        # Check total count
        assert len(path) == grid.total_tiles

        # Check all cells are covered exactly once
        all_positions = set()
        for row in range(grid.rows):
            for col in range(grid.columns):
                all_positions.add(Position(row, col))

        assert set(path) == all_positions

    def test_path_is_connected(self) -> None:
        """Each consecutive pair of positions should be adjacent."""
        grid = Grid(columns=5, rows=5)
        path = generate_boustrophedon_path(grid)

        for i in range(len(path) - 1):
            pos1 = path[i]
            pos2 = path[i + 1]
            row_diff = abs(pos2.row - pos1.row)
            col_diff = abs(pos2.col - pos1.col)
            # Must be exactly one step away (horizontally or vertically)
            assert (row_diff == 1 and col_diff == 0) or (
                row_diff == 0 and col_diff == 1
            ), f"Non-adjacent positions: {pos1} -> {pos2}"


class TestGenerateMoves:
    def test_single_cell_no_moves(self) -> None:
        path = [Position(0, 0)]
        moves = list(generate_moves(path))
        assert moves == []

    def test_horizontal_right_move(self) -> None:
        path = [Position(0, 0), Position(0, 1)]
        moves = list(generate_moves(path))
        assert len(moves) == 1
        assert moves[0].direction == Direction.RIGHT

    def test_horizontal_left_move(self) -> None:
        path = [Position(0, 1), Position(0, 0)]
        moves = list(generate_moves(path))
        assert len(moves) == 1
        assert moves[0].direction == Direction.LEFT

    def test_vertical_down_move(self) -> None:
        path = [Position(0, 0), Position(1, 0)]
        moves = list(generate_moves(path))
        assert len(moves) == 1
        assert moves[0].direction == Direction.DOWN

    def test_vertical_up_move(self) -> None:
        path = [Position(1, 0), Position(0, 0)]
        moves = list(generate_moves(path))
        assert len(moves) == 1
        assert moves[0].direction == Direction.UP

    def test_2x2_moves(self) -> None:
        grid = Grid(columns=2, rows=2)
        path = generate_boustrophedon_path(grid)
        moves = list(generate_moves(path))

        assert len(moves) == 3
        assert moves[0].direction == Direction.RIGHT  # (0,0) -> (0,1)
        assert moves[1].direction == Direction.DOWN  # (0,1) -> (1,1)
        assert moves[2].direction == Direction.LEFT  # (1,1) -> (1,0)

    def test_move_key_property(self) -> None:
        path = [Position(0, 0), Position(0, 1)]
        moves = list(generate_moves(path))
        assert moves[0].key == "right"

    def test_invalid_diagonal_move_raises(self) -> None:
        path = [Position(0, 0), Position(1, 1)]  # Diagonal - invalid
        with pytest.raises(ValueError, match="Invalid move"):
            list(generate_moves(path))

    def test_invalid_jump_move_raises(self) -> None:
        path = [Position(0, 0), Position(0, 2)]  # Jump - invalid
        with pytest.raises(ValueError, match="Invalid move"):
            list(generate_moves(path))


class TestVisualizePath:
    def test_2x2_visualization(self) -> None:
        grid = Grid(columns=2, rows=2)
        path = generate_boustrophedon_path(grid)
        viz = visualize_path(grid, path)

        # Should show numbers 1-4 with arrows
        assert "1" in viz
        assert "2" in viz
        assert "3" in viz
        assert "4" in viz
        assert "→" in viz
        assert "↓" in viz
        assert "←" in viz

    def test_visualization_returns_string(self) -> None:
        grid = Grid(columns=3, rows=2)
        path = generate_boustrophedon_path(grid)
        viz = visualize_path(grid, path)
        assert isinstance(viz, str)
        assert len(viz) > 0


class TestDirection:
    def test_direction_values(self) -> None:
        assert Direction.UP.value == "up"
        assert Direction.DOWN.value == "down"
        assert Direction.LEFT.value == "left"
        assert Direction.RIGHT.value == "right"
