# 8-Puzzle: BFS vs A*

A sliding-puzzle game with an AI that solves it. Human play plus four search algorithms, a Tkinter GUI, and a comparison table.

## Run
    python main.py            # GUI (needs Python 3.8+ with Tkinter, included on Windows/macOS)
    python -m unittest discover -s tests

## Structure
| File | Job |
|---|---|
| eight_puzzle/puzzle.py | Environment: board, legal moves, solvability, input validation, scramble |
| eight_puzzle/heuristics.py | Manhattan distance, misplaced tiles |
| eight_puzzle/search.py | BFS, A*, Greedy best-first, SearchResult |
| eight_puzzle/game.py | Game state and rules, no GUI code |
| eight_puzzle/gui.py | Tkinter interface |
| tests/test_all.py | Unit tests |

## Features
- Click a tile or use the arrow keys to play.
- Difficulty (Easy / Medium / Hard) sets how many random moves scramble the board, so every board is solvable.
- AI algorithm selector: BFS, A* (Manhattan), A* (Misplaced), Greedy (Manhattan).
- Hint, animated "Solve with AI", and "Compare all algorithms" (moves, nodes expanded, time).
- Custom board input with validation: wrong length, non-digits, repeated numbers, and unsolvable boards are rejected with a message.
