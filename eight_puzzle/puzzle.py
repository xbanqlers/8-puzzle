"""Environment: board representation, legal moves, solvability, input validation."""
import random

SIZE = 3
GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)  # 0 is the blank
MOVES = {"Up": (-1, 0), "Down": (1, 0), "Left": (0, -1), "Right": (0, 1)}


class InvalidBoardError(ValueError):
    """Raised when a user supplied board is not a valid 8-puzzle board."""


def parse_board(text):
    """Turn text like '1 2 3 4 0 5 6 7 8' (or '123405678') into a board tuple.

    Raises InvalidBoardError with a readable message for every kind of bad input.
    """
    cleaned = text.replace(",", " ").strip()
    tokens = cleaned.split() if " " in cleaned else list(cleaned)
    if len(tokens) != SIZE * SIZE:
        raise InvalidBoardError(f"Enter exactly {SIZE * SIZE} numbers (got {len(tokens)}).")
    if not all(t.isdigit() for t in tokens):
        raise InvalidBoardError("Only digits 0-8 are allowed (0 is the blank).")
    board = tuple(int(t) for t in tokens)
    if sorted(board) != list(range(SIZE * SIZE)):
        raise InvalidBoardError("Use each number from 0 to 8 exactly once.")
    return board


def is_solvable(board):
    """A 3x3 board is solvable iff the number of inversions is even."""
    tiles = [t for t in board if t != 0]
    inversions = sum(
        1 for i in range(len(tiles)) for j in range(i + 1, len(tiles)) if tiles[i] > tiles[j]
    )
    return inversions % 2 == 0


def blank_position(board):
    return divmod(board.index(0), SIZE)


def apply_move(board, move):
    """Slide the blank in the given direction. Returns the new board or None if illegal."""
    row, col = blank_position(board)
    d_row, d_col = MOVES[move]
    new_row, new_col = row + d_row, col + d_col
    if not (0 <= new_row < SIZE and 0 <= new_col < SIZE):
        return None
    cells = list(board)
    a, b = row * SIZE + col, new_row * SIZE + new_col
    cells[a], cells[b] = cells[b], cells[a]
    return tuple(cells)


def neighbors(board):
    """Yield (move, next_board) for every legal move."""
    for move in MOVES:
        nxt = apply_move(board, move)
        if nxt is not None:
            yield move, nxt


def scramble(steps, rng=random):
    """Random walk from the goal, so the result is always solvable."""
    board, previous = GOAL, None
    for _ in range(steps):
        options = [b for _, b in neighbors(board) if b != previous]
        previous, board = board, rng.choice(options)
    return board
