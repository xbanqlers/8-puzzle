"""Tkinter interface. Talks to the Game class only; contains no search logic."""
import tkinter as tk
from tkinter import messagebox, ttk

from .desktop_icon import create_shortcut
from .game import DIFFICULTY_STEPS, Game
from .puzzle import SIZE, InvalidBoardError
from .search import ALGORITHMS

TILE = 96  # base tile size; also sets the smallest window we allow
COLORS = {"bg": "#1e2430", "tile": "#3b82f6", "tile_text": "#ffffff", "blank": "#2a3140",
          "panel": "#262d3b", "text": "#e5e7eb", "accent": "#22c55e"}
# Arrow keys move the blank's neighbour tile, so the tile slides the way the arrow points.
OPPOSITE = {"Up": "Down", "Down": "Up", "Left": "Right", "Right": "Left"}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("8-Puzzle - BFS vs A*")
        self.configure(bg=COLORS["bg"])
        self.resizable(True, True)  # the window can be resized and maximised
        self.game = Game()
        self.playing_solution = False
        self._fullscreen = False
        self._build_widgets()
        self._bind_keys()
        self._set_minimum_size()
        self._place_window()
        self.refresh()

    # ---------- layout ----------
    def _set_minimum_size(self):
        """Never let the window shrink below the size the side panel needs."""
        self.update_idletasks()
        width = self.canvas.winfo_reqwidth() + self.panel.winfo_reqwidth() + 60
        height = max(self.canvas.winfo_reqheight(), self.panel.winfo_reqheight()) + 50
        self.minsize(width, height)

    def _place_window(self):
        """Open at a generous size, centred on the screen."""
        screen_w, screen_h = self.winfo_screenwidth(), self.winfo_screenheight()
        width = min(1280, int(screen_w * 0.88))
        height = min(900, int(screen_h * 0.88))
        min_width, min_height = self.minsize()  # never open smaller than the layout needs
        width, height = max(width, min_width), max(height, min_height)
        x = max(0, (screen_w - width) // 2)
        y = max(0, (screen_h - height) // 2 - 20)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _build_widgets(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)  # the board takes the extra space

        self.canvas = tk.Canvas(self, width=TILE * SIZE, height=TILE * SIZE,
                                bg=COLORS["bg"], highlightthickness=0)
        self.canvas.grid(row=0, column=0, padx=16, pady=16, sticky="nsew")
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<Configure>", lambda _event: self.refresh())

        panel = self.panel = tk.Frame(self, bg=COLORS["panel"], padx=14, pady=14)
        panel.grid(row=0, column=1, padx=(0, 16), pady=16, sticky="nsew")

        self.status = tk.StringVar()
        tk.Label(panel, textvariable=self.status, bg=COLORS["panel"], fg=COLORS["accent"],
                 font=("Segoe UI", 13, "bold")).pack(anchor="w")

        self.difficulty = self._combo(panel, "Difficulty", list(DIFFICULTY_STEPS), "Easy")
        self._button(panel, "New game", self._new_game)

        self.algorithm = self._combo(panel, "AI algorithm", list(ALGORITHMS), "A* (Manhattan)")
        self._button(panel, "Hint (next move)", self._hint)
        self._button(panel, "Solve with AI", self._solve)
        self._button(panel, "Compare all algorithms", self._compare)

        tk.Label(panel, text="Custom board (0 = blank)", bg=COLORS["panel"], fg=COLORS["text"]
                 ).pack(anchor="w", pady=(12, 2))
        self.entry = tk.Entry(panel, width=26)
        self.entry.pack(anchor="w", fill="x")
        self.entry.insert(0, "1 2 3 4 0 6 7 5 8")
        self._button(panel, "Load board", self._load_custom)

        self.info = tk.Text(panel, width=44, height=9, bg=COLORS["bg"], fg=COLORS["text"],
                            relief="flat", bd=0, highlightthickness=0, padx=8, pady=6,
                            font=("Consolas", 10), state="disabled", wrap="none")
        self.info.pack(pady=(12, 6), fill="both", expand=True)

        self._button(panel, "Fullscreen (F11)", self._toggle_fullscreen)
        self._button(panel, "Create desktop icon", self._desktop_icon)

    def _combo(self, parent, label, values, default):
        tk.Label(parent, text=label, bg=COLORS["panel"], fg=COLORS["text"]).pack(anchor="w", pady=(10, 2))
        box = ttk.Combobox(parent, values=values, state="readonly", width=24)
        box.set(default)
        box.pack(anchor="w", fill="x")
        return box

    def _button(self, parent, text, command):
        ttk.Button(parent, text=text, command=command, width=26).pack(anchor="w", pady=3, fill="x")

    def _bind_keys(self):
        for key in OPPOSITE:
            self.bind(f"<{key}>", lambda _event, k=key: self._on_key(k))
        self.bind("<F11>", self._toggle_fullscreen)
        self.bind("<Escape>", self._leave_fullscreen)

    # ---------- drawing ----------
    def _metrics(self):
        """Tile size and board offset, recalculated for the current canvas size."""
        width, height = self.canvas.winfo_width(), self.canvas.winfo_height()
        if width <= 1 or height <= 1:  # not mapped yet
            width = height = TILE * SIZE
        tile = max(32.0, min(width, height) / SIZE)
        return tile, (width - tile * SIZE) / 2, (height - tile * SIZE) / 2

    def refresh(self):
        tile, offset_x, offset_y = self._metrics()
        pad = tile * 0.045
        font = ("Segoe UI", max(10, int(tile * 0.36)), "bold")
        self.canvas.delete("all")
        for index, value in enumerate(self.game.board):
            row, col = divmod(index, SIZE)
            x, y = offset_x + col * tile, offset_y + row * tile
            color = COLORS["blank"] if value == 0 else COLORS["tile"]
            self.canvas.create_rectangle(x + pad, y + pad, x + tile - pad, y + tile - pad,
                                         fill=color, outline="")
            if value:
                self.canvas.create_text(x + tile / 2, y + tile / 2, text=str(value),
                                        fill=COLORS["tile_text"], font=font)
        state = "Solved!" if self.game.is_won else "Playing"
        self.status.set(f"{state}   |   Moves: {self.game.moves_made}")

    def _show(self, text):
        self.info.configure(state="normal")
        self.info.delete("1.0", "end")
        self.info.insert("end", text)
        self.info.configure(state="disabled")

    # ---------- human input ----------
    def _on_click(self, event):
        if self.playing_solution:
            return
        tile, offset_x, offset_y = self._metrics()
        col = int((event.x - offset_x) // tile)
        row = int((event.y - offset_y) // tile)
        if 0 <= row < SIZE and 0 <= col < SIZE and self.game.move_tile(row * SIZE + col):
            self._after_move()

    def _on_key(self, key):
        if not self.playing_solution and self.game.move(OPPOSITE[key]):
            self._after_move()

    def _after_move(self):
        self.refresh()
        if self.game.is_won:
            messagebox.showinfo("Well done", f"Solved in {self.game.moves_made} moves!")

    # ---------- buttons ----------
    def _new_game(self):
        self.game.new_game(self.difficulty.get())
        self._show("")
        self.refresh()

    def _load_custom(self):
        try:
            self.game.load_text(self.entry.get())
        except InvalidBoardError as error:
            messagebox.showerror("Invalid board", str(error))
            return
        self._show("")
        self.refresh()

    def _hint(self):
        result = self.game.solve(self.algorithm.get())
        if result.solved and result.moves:
            self._show(f"Hint: slide the blank {result.moves[0]}\n(solution has {result.length} moves)")

    def _solve(self):
        if self.playing_solution or self.game.is_won:
            return
        result = self.game.solve(self.algorithm.get())
        self._show(self._format(result))
        self.playing_solution = True
        self._animate(list(result.moves))

    def _animate(self, moves):
        if not moves:
            self.playing_solution = False
            return
        self.game.move(moves.pop(0))
        self.refresh()
        self.after(350, lambda: self._animate(moves))

    def _compare(self):
        lines = [f"{'Algorithm':<20}{'Moves':>6}{'Nodes':>8}{'ms':>7}"]
        for r in self.game.compare_all():
            lines.append(f"{r.algorithm:<20}{r.length:>6}{r.nodes_expanded:>8}{r.seconds * 1000:>7.1f}")
        self._show("\n".join(lines))

    def _toggle_fullscreen(self, _event=None):
        self._fullscreen = not self._fullscreen
        self.attributes("-fullscreen", self._fullscreen)
        return "break"

    def _leave_fullscreen(self, _event=None):
        if self._fullscreen:
            self._fullscreen = False
            self.attributes("-fullscreen", False)

    def _desktop_icon(self):
        try:
            path = create_shortcut()
        except Exception as error:  # reported to the user instead of crashing the game
            messagebox.showerror("Desktop icon", f"Could not create the icon.\n\n{error}")
            return
        messagebox.showinfo("Desktop icon",
                            f"A shortcut called '8-Puzzle' is now on your Desktop.\n\n{path}")

    @staticmethod
    def _format(result):
        return (f"{result.algorithm}\nSolution length : {result.length} moves\n"
                f"Nodes expanded  : {result.nodes_expanded}\nTime            : {result.seconds * 1000:.1f} ms")


def main():
    App().mainloop()
