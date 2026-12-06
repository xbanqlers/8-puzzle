"""Search algorithms. Each solver returns a SearchResult (path + performance numbers)."""
import heapq
import itertools
import time
from collections import deque
from dataclasses import dataclass, field

from .heuristics import HEURISTICS
from .puzzle import GOAL, neighbors


@dataclass
class SearchResult:
    algorithm: str
    moves: list = field(default_factory=list)  # e.g. ["Up", "Left", ...]
    nodes_expanded: int = 0
    seconds: float = 0.0
    solved: bool = False

    @property
    def length(self):
        return len(self.moves)


def _rebuild_moves(parents, board):
    """Walk back from `board` to the start using the parents map."""
    moves = []
    while parents[board] is not None:
        board, move = parents[board]
        moves.append(move)
    moves.reverse()
    return moves


def _finish(name, parents, goal_board, expanded, started):
    solved = goal_board is not None
    moves = _rebuild_moves(parents, goal_board) if solved else []
    return SearchResult(name, moves, expanded, time.perf_counter() - started, solved)


def bfs(start):
    """Breadth-first search: always finds the fewest moves, but expands many states."""
    started = time.perf_counter()
    parents = {start: None}
    frontier = deque([start])
    expanded = 0
    while frontier:
        board = frontier.popleft()
        if board == GOAL:
            return _finish("BFS", parents, board, expanded, started)
        expanded += 1
        for move, nxt in neighbors(board):
            if nxt not in parents:
                parents[nxt] = (board, move)
                frontier.append(nxt)
    return _finish("BFS", parents, None, expanded, started)


def best_first(start, name, heuristic, use_cost):
    """Best-first search ordered by f = g + h (A*) or just h (Greedy).

    g = moves made so far, h = heuristic estimate to the goal.
    """
    started = time.perf_counter()
    parents = {start: None}
    best_g = {start: 0}
    tie = itertools.count()  # keeps heap ordering stable when f is equal
    frontier = [(heuristic(start), next(tie), 0, start)]
    expanded = 0
    while frontier:
        _, _, g, board = heapq.heappop(frontier)
        if board == GOAL:
            return _finish(name, parents, board, expanded, started)
        if g > best_g[board]:
            continue  # stale heap entry, a cheaper route was found already
        expanded += 1
        for move, nxt in neighbors(board):
            new_g = g + 1
            if nxt not in best_g or new_g < best_g[nxt]:
                best_g[nxt] = new_g
                parents[nxt] = (board, move)
                f = heuristic(nxt) + (new_g if use_cost else 0)
                heapq.heappush(frontier, (f, next(tie), new_g, nxt))
    return _finish(name, parents, None, expanded, started)


# name shown to the user -> function(start) -> SearchResult
ALGORITHMS = {
    "BFS": bfs,
    "A* (Manhattan)": lambda s: best_first(s, "A* (Manhattan)", HEURISTICS["Manhattan"], True),
    "A* (Misplaced)": lambda s: best_first(s, "A* (Misplaced)", HEURISTICS["Misplaced"], True),
    "Greedy (Manhattan)": lambda s: best_first(s, "Greedy (Manhattan)", HEURISTICS["Manhattan"], False),
}


def solve(start, algorithm):
    return ALGORITHMS[algorithm](start)
