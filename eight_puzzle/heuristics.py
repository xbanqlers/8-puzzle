"""Heuristic functions h(n) used by the informed searches."""
from .puzzle import GOAL, SIZE


def misplaced_tiles(board):
    """Number of tiles (not the blank) that are not in their goal cell."""
    return sum(1 for tile, goal in zip(board, GOAL) if tile != 0 and tile != goal)


def manhattan(board):
    """Sum of horizontal + vertical distances of every tile from its goal cell."""
    total = 0
    for index, tile in enumerate(board):
        if tile == 0:
            continue
        goal_index = tile - 1
        total += abs(index // SIZE - goal_index // SIZE) + abs(index % SIZE - goal_index % SIZE)
    return total


HEURISTICS = {"Manhattan": manhattan, "Misplaced": misplaced_tiles}
