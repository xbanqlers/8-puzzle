"""Game logic (no GUI code): keeps the current board, move counter and AI hints."""
from .puzzle import GOAL, MOVES, InvalidBoardError, apply_move, is_solvable, parse_board, scramble
from .search import ALGORITHMS, solve

DELTA_TO_MOVE = {delta: name for name, delta in MOVES.items()}
DIFFICULTY_STEPS = {"Easy": 8, "Medium": 20, "Hard": 60}


class Game:
    def __init__(self):
        self.board = GOAL
        self.moves_made = 0
        self.new_game("Easy")

    # ---- setting up a board ----
    def new_game(self, difficulty):
        self.set_board(scramble(DIFFICULTY_STEPS[difficulty]))

    def load_text(self, text):
        """Load a custom board; raises InvalidBoardError for bad or unsolvable input."""
        board = parse_board(text)
        if not is_solvable(board):
            raise InvalidBoardError("This arrangement is unsolvable (odd number of inversions).")
        self.set_board(board)

    def set_board(self, board):
        self.board = board
        self.moves_made = 0

    # ---- playing ----
    @property
    def is_won(self):
        return self.board == GOAL

    def move(self, direction):
        """Slide the blank. Returns True if the move was legal."""
        nxt = apply_move(self.board, direction)
        if nxt is None:
            return False
        self.board = nxt
        self.moves_made += 1
        return True

    def move_tile(self, index):
        """Move the tile at `index` into the blank if it is adjacent. Returns True if moved."""
        blank = self.board.index(0)
        row, col = divmod(index, 3)
        b_row, b_col = divmod(blank, 3)
        # the blank moves opposite to the direction the tile moves
        delta = (row - b_row, col - b_col)
        direction = DELTA_TO_MOVE.get(delta)
        return direction is not None and self.move(direction)

    # ---- AI ----
    def solve(self, algorithm):
        return solve(self.board, algorithm)

    def compare_all(self):
        return [solve(self.board, name) for name in ALGORITHMS]
