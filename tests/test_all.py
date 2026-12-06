import unittest

from eight_puzzle.game import Game
from eight_puzzle.heuristics import manhattan, misplaced_tiles
from eight_puzzle.puzzle import GOAL, InvalidBoardError, apply_move, is_solvable, parse_board, scramble
from eight_puzzle.search import ALGORITHMS, solve


def replay(board, moves):
    for m in moves:
        board = apply_move(board, m)
    return board


class PuzzleTests(unittest.TestCase):
    def test_parse_valid(self):
        self.assertEqual(parse_board("1 2 3 4 5 6 7 8 0"), GOAL)
        self.assertEqual(parse_board("123456780"), GOAL)

    def test_parse_invalid(self):
        for bad in ["", "1 2 3", "1 2 3 4 5 6 7 8 8", "a b c d e f g h i", "1 2 3 4 5 6 7 8 9", "1 2 3 4 5 6 7 8 -1"]:
            with self.assertRaises(InvalidBoardError):
                parse_board(bad)

    def test_solvability(self):
        self.assertTrue(is_solvable(GOAL))
        self.assertFalse(is_solvable((1, 2, 3, 4, 5, 6, 8, 7, 0)))

    def test_illegal_move(self):
        self.assertIsNone(apply_move(GOAL, "Down"))
        self.assertIsNone(apply_move(GOAL, "Right"))

    def test_scramble_is_solvable(self):
        for _ in range(50):
            self.assertTrue(is_solvable(scramble(40)))


class HeuristicTests(unittest.TestCase):
    def test_values(self):
        self.assertEqual(manhattan(GOAL), 0)
        self.assertEqual(misplaced_tiles(GOAL), 0)
        self.assertEqual(manhattan((1, 2, 3, 4, 5, 6, 0, 7, 8)), 2)
        self.assertEqual(misplaced_tiles((1, 2, 3, 4, 5, 6, 0, 7, 8)), 2)


class SearchTests(unittest.TestCase):
    HARD = (8, 6, 7, 2, 5, 4, 3, 0, 1)  # needs 31 moves, the hardest case

    def test_every_algorithm_reaches_goal(self):
        for name in ALGORITHMS:
            result = solve((1, 2, 3, 4, 0, 6, 7, 5, 8), name)
            self.assertTrue(result.solved, name)
            self.assertEqual(replay((1, 2, 3, 4, 0, 6, 7, 5, 8), result.moves), GOAL)

    def test_optimal_algorithms_agree(self):
        lengths = {solve(self.HARD, n).length for n in ("BFS", "A* (Manhattan)", "A* (Misplaced)")}
        self.assertEqual(lengths, {31})

    def test_astar_expands_fewer_than_bfs(self):
        self.assertLess(solve(self.HARD, "A* (Manhattan)").nodes_expanded, solve(self.HARD, "BFS").nodes_expanded)

    def test_already_solved(self):
        self.assertEqual(solve(GOAL, "BFS").length, 0)


class GameTests(unittest.TestCase):
    def test_moves_and_win(self):
        g = Game()
        g.set_board((1, 2, 3, 4, 5, 6, 7, 0, 8))
        self.assertTrue(g.move_tile(8))
        self.assertTrue(g.is_won)
        self.assertEqual(g.moves_made, 1)

    def test_non_adjacent_click_ignored(self):
        g = Game()
        g.set_board((1, 2, 3, 4, 5, 6, 7, 0, 8))
        self.assertFalse(g.move_tile(0))

    def test_unsolvable_rejected(self):
        with self.assertRaises(InvalidBoardError):
            Game().load_text("1 2 3 4 5 6 8 7 0")


if __name__ == "__main__":
    unittest.main()
