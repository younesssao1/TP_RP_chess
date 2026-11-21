import math
import tkinter as tk


class KnightTourGUI:
    CELL = 76
    MARGIN = 34
    FRAMES = 14                      # frames of one knight hop

    # window colors
    BG = "#262421"
    PANEL = "#2f2c29"
    FG = "#e8e6e3"
    MUTED = "#9a958f"
    ACCENT = "#7fa650"

    # board colors
    LIGHT = "#eeeed2"
    DARK = "#769656"
    LIGHT_V = "#d6e28a"
    DARK_V = "#a6bc4a"
    LIGHT_CUR = "#f6f669"
    DARK_CUR = "#baca2b"
    TRAIL = "#e76f51"
    NUM_ON_LIGHT = "#5d6e2c"
    NUM_ON_DARK = "#f1f5d2"

    def __init__(self, knight, generation=None):
        self.path = list(knight.path)          # list of (x, y): x = column, y = row
        self.fitness = knight.fitness
        self.generation = generation

        self.step = 0
        self.playing = False
        self.busy = False
        self.after_id = None
        self.run_id = 0
        self.current = None
        self.knight_pos = (0, 0)
        self.knight_lift = 0

        self.root = tk.Tk()
        self.root.title("Knight's Tour")
        self.root.configure(bg=self.BG)
        self.root.resizable(False, False)

        board = 8 * self.CELL + 2 * self.MARGIN
        self.canvas = tk.Canvas(self.root, width=board, height=board,
                                bg=self.BG, highlightthickness=0)
        self.canvas.grid(row=0, column=0, padx=(16, 8), pady=16)

        self.show_trail = tk.BooleanVar(value=True)
        self.speed = tk.IntVar(value=7)

        self.squares = {}
        self.build_panel()
        self.draw_board()
        self.reset()
        self.center_window()

    # ------------------------------------------------------------------ UI
    def build_panel(self):
        panel = tk.Frame(self.root, bg=self.PANEL, padx=20, pady=18)
        panel.grid(row=0, column=1, sticky="ns", padx=(8, 16), pady=16)

        tk.Label(panel, text="Knight's Tour", bg=self.PANEL, fg=self.FG,
                 font=("Helvetica", 20, "bold")).pack(anchor="w")
        tk.Label(panel, text="Solved with a genetic algorithm", bg=self.PANEL,
                 fg=self.MUTED, font=("Helvetica", 10)).pack(anchor="w", pady=(0, 16))

        self.stat(panel, "Generation",
                  str(self.generation) if self.generation is not None else "-")
        self.stat(panel, "Fitness", f"{self.fitness} / {len(self.path)}")

        tk.Label(panel, text="Progress", bg=self.PANEL, fg=self.MUTED,
                 font=("Helvetica", 10)).pack(anchor="w", pady=(12, 2))
        self.progress_label = tk.Label(panel, text="", bg=self.PANEL, fg=self.FG,
                                       font=("Helvetica", 13, "bold"))
        self.progress_label.pack(anchor="w")
        self.bar = tk.Canvas(panel, width=210, height=8, bg="#444", highlightthickness=0)
        self.bar.pack(anchor="w", pady=(4, 16))
        self.bar_fill = self.bar.create_rectangle(0, 0, 0, 8, fill=self.ACCENT, outline="")

        row = tk.Frame(panel, bg=self.PANEL)
        row.pack(anchor="w", pady=(0, 8))
        self.play_btn = self.button(row, "Pause", self.toggle)
        self.play_btn.pack(side="left", padx=(0, 8))
        self.button(row, "Step", self.step_once).pack(side="left", padx=(0, 8))
        self.button(row, "Restart", self.restart).pack(side="left")

        tk.Label(panel, text="Speed", bg=self.PANEL, fg=self.MUTED,
                 font=("Helvetica", 10)).pack(anchor="w", pady=(12, 0))
        tk.Scale(panel, from_=1, to=10, orient="horizontal", variable=self.speed,
                 length=210, showvalue=False, bg=self.PANEL, fg=self.FG,
                 troughcolor="#444", highlightthickness=0, bd=0,
                 activebackground=self.ACCENT).pack(anchor="w")

        tk.Checkbutton(panel, text="Show path", variable=self.show_trail,
                       command=self.toggle_trail, bg=self.PANEL, fg=self.FG,
                       selectcolor="#444", activebackground=self.PANEL,
                       activeforeground=self.FG, highlightthickness=0,
                       font=("Helvetica", 11)).pack(anchor="w", pady=(10, 0))

        self.status = tk.Label(panel, text="", bg=self.PANEL, fg=self.ACCENT,
                               font=("Helvetica", 12, "bold"))
        self.status.pack(anchor="w", pady=(18, 0))

    def stat(self, parent, name, value):
        tk.Label(parent, text=name, bg=self.PANEL, fg=self.MUTED,
                 font=("Helvetica", 10)).pack(anchor="w")
        tk.Label(parent, text=value, bg=self.PANEL, fg=self.FG,
                 font=("Helvetica", 13, "bold")).pack(anchor="w", pady=(0, 6))

    def button(self, parent, text, command):
        return tk.Button(parent, text=text, command=command, bg=self.ACCENT,
                         fg="white", activebackground="#6a8f42",
                         activeforeground="white", relief="flat", bd=0,
                         padx=12, pady=6, cursor="hand2",
                         font=("Helvetica", 11, "bold"))

    def center_window(self):
        self.root.update_idletasks()
        w, h = self.root.winfo_reqwidth(), self.root.winfo_reqheight()
        x = (self.root.winfo_screenwidth() - w) // 2
        y = (self.root.winfo_screenheight() - h) // 2
        self.root.geometry(f"+{x}+{max(y, 0)}")

    # --------------------------------------------------------------- board
    def square_box(self, x, y):
        x0 = self.MARGIN + x * self.CELL
        y0 = self.MARGIN + y * self.CELL
        return x0, y0, x0 + self.CELL, y0 + self.CELL

    def center(self, x, y):
        x0, y0, x1, y1 = self.square_box(x, y)
        return (x0 + x1) / 2, (y0 + y1) / 2

    def draw_board(self):
        m, c = self.MARGIN, self.CELL
        self.canvas.create_rectangle(m - 2, m - 2, m + 8 * c + 2, m + 8 * c + 2,
                                     fill="#000", outline="")
        for y in range(8):
            for x in range(8):
                color = self.LIGHT if (x + y) % 2 == 0 else self.DARK
                self.squares[(x, y)] = self.canvas.create_rectangle(
                    *self.square_box(x, y), fill=color, outline=color)

        for i in range(8):
            p = m + i * c + c / 2
            far = m + 8 * c + m / 2
            near = m / 2
            label = str(i + 1)
            for pos in ((p, near), (p, far), (near, p), (far, p)):
                self.canvas.create_text(*pos, text=label, fill=self.MUTED,
                                        font=("Helvetica", 11, "bold"))

    def base_color(self, x, y):
        return self.LIGHT if (x + y) % 2 == 0 else self.DARK

    def paint(self, x, y, kind):
        light = (x + y) % 2 == 0
        if kind == "base":
            color = self.LIGHT if light else self.DARK
        elif kind == "visited":
            color = self.LIGHT_V if light else self.DARK_V
        else:
            color = self.LIGHT_CUR if light else self.DARK_CUR
        self.canvas.itemconfig(self.squares[(x, y)], fill=color, outline=color)

    def raise_layers(self):
        self.canvas.tag_raise("num")
        self.canvas.tag_raise("shadow")
        self.canvas.tag_raise("knight")

    # -------------------------------------------------------------- knight
    # ---- knight silhouette (100 x 100 design space, facing left) ----
    HEAD = [(26, 80), (74, 80), (75, 68), (78, 56), (77, 42), (72, 28), (67, 18),
            (66, 7), (61, 12), (57, 6), (53, 15), (45, 19), (35, 26), (25, 36),
            (15, 46), (9, 54), (10, 60), (16, 63), (23, 61), (29, 56), (36, 51),
            (42, 51), (45, 56), (40, 65), (33, 72)]
    BASE = [(24, 78), (76, 78), (80, 85), (82, 92), (18, 92), (20, 85)]
    MANE = [(66, 16), (72, 28), (77, 42), (79, 56), (76, 68)]
    SHEEN = [(46, 24), (38, 30), (30, 38), (22, 47), (16, 53)]

    @staticmethod
    def smooth_closed(pts, rounds=3):
        for _ in range(rounds):
            new = []
            for i in range(len(pts)):
                p, q = pts[i], pts[(i + 1) % len(pts)]
                new.append((0.75 * p[0] + 0.25 * q[0], 0.75 * p[1] + 0.25 * q[1]))
                new.append((0.25 * p[0] + 0.75 * q[0], 0.25 * p[1] + 0.75 * q[1]))
            pts = new
        return pts

    @staticmethod
    def smooth_open(pts, rounds=3):
        for _ in range(rounds):
            new = [pts[0]]
            for i in range(len(pts) - 1):
                p, q = pts[i], pts[i + 1]
                new.append((0.75 * p[0] + 0.25 * q[0], 0.75 * p[1] + 0.25 * q[1]))
                new.append((0.25 * p[0] + 0.75 * q[0], 0.25 * p[1] + 0.75 * q[1]))
            new.append(pts[-1])
            pts = new
        return pts

    def draw_knight(self, cx, cy):
        s = self.CELL * 0.80 / 100

        def P(points):
            out = []
            for px, py in points:
                out += [cx + (px - 50) * s, cy + (py - 50) * s]
            return out

        body = "#1c1c1c"
        shine = "#5b5b5b"

        # soft shadow on the board
        self.canvas.create_oval(cx - 25, cy + 22, cx + 25, cy + 31,
                                fill="#4a5f3a", outline="", tags="shadow")

        # base (plinth)
        self.canvas.create_polygon(P(self.BASE), fill=body, outline="#000",
                                   width=1, tags="knight")
        self.canvas.create_line(P([(24, 86), (76, 86)]), fill=shine, width=2,
                                tags="knight")

        # head and neck
        self.canvas.create_polygon(P(self.smooth_closed(self.HEAD)), fill=body,
                                   outline="#000", width=1, tags="knight")

        # mane and sheen
        self.canvas.create_line(P(self.smooth_open(self.MANE)), fill="#4a4a4a",
                                width=3, capstyle="round", joinstyle="round",
                                tags="knight")
        self.canvas.create_line(P(self.smooth_open(self.SHEEN)), fill=shine,
                                width=2, capstyle="round", joinstyle="round",
                                tags="knight")

        # eye, nostril, mouth
        self.canvas.create_oval(P([(36.5, 31.5), (42, 36.5)]), fill="#e4e4e4",
                                outline="", tags="knight")
        self.canvas.create_oval(P([(38.3, 32.5), (41, 35.5)]), fill="#000",
                                outline="", tags="knight")
        self.canvas.create_oval(P([(12, 52), (16, 56)]), fill="#777",
                                outline="", tags="knight")
        self.canvas.create_line(P([(17, 61), (24, 58)]), fill="#777", width=2,
                                capstyle="round", tags="knight")

        self.knight_pos = (cx, cy)
        self.knight_lift = 0
        self.raise_layers()

    def hop(self, start, end, n, token, done):
        """Slide the knight from start to end with a small jump."""
        if token != self.run_id:
            return
        t = n / self.FRAMES
        e = t * t * (3 - 2 * t)
        x = start[0] + (end[0] - start[0]) * e
        y = start[1] + (end[1] - start[1]) * e
        lift = math.sin(math.pi * t) * 12

        kx, ky = self.knight_pos
        self.canvas.move("shadow", x - kx, y - ky)
        self.canvas.move("knight", x - kx, (y - lift) - (ky - self.knight_lift))
        self.knight_pos = (x, y)
        self.knight_lift = lift

        if n < self.FRAMES:
            self.root.after(14, self.hop, start, end, n + 1, token, done)
        else:
            done()

    # ----------------------------------------------------------- stepping
    def mark_visited(self, i):
        x, y = self.path[i]
        if self.current is not None:
            self.paint(*self.current, "visited")
        self.paint(x, y, "current")
        self.current = (x, y)

        x0, y0, _, _ = self.square_box(x, y)
        color = self.NUM_ON_LIGHT if (x + y) % 2 == 0 else self.NUM_ON_DARK
        self.canvas.create_text(x0 + 8, y0 + 6, text=str(i + 1), anchor="nw",
                                fill=color, font=("Helvetica", 11, "bold"),
                                tags="num")
        if i > 0:
            px, py = self.center(*self.path[i - 1])
            cx, cy = self.center(x, y)
            state = "normal" if self.show_trail.get() else "hidden"
            self.canvas.create_line(px, py, cx, cy, fill=self.TRAIL, width=3,
                                    arrow=tk.LAST, arrowshape=(10, 12, 5),
                                    capstyle="round", state=state, tags="trail")
        self.canvas.tag_lower("trail", "num")
        self.raise_layers()

    def advance(self, done=None):
        if self.busy or self.step >= len(self.path):
            return False
        i = self.step
        self.busy = True
        token = self.run_id
        start = self.knight_pos
        end = self.center(*self.path[i])

        def arrived():
            if token != self.run_id:
                return
            self.busy = False
            self.mark_visited(i)
            self.step = i + 1
            self.update_panel()
            if done:
                done()

        self.hop(start, end, 1, token, arrived)
        return True

    # ------------------------------------------------------------ controls
    def delay(self):
        return 1100 - self.speed.get() * 100

    def tick(self):
        if not self.playing:
            return
        if self.step >= len(self.path):
            self.playing = False
            self.update_panel()
            return
        if not self.advance(done=self.schedule):
            self.schedule()

    def schedule(self):
        if self.playing:
            self.after_id = self.root.after(self.delay(), self.tick)

    def play(self):
        self.playing = True
        self.update_panel()
        self.tick()

    def pause(self):
        self.playing = False
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.update_panel()

    def toggle(self):
        if self.playing:
            self.pause()
        elif self.step >= len(self.path):
            self.restart()
        else:
            self.play()

    def step_once(self):
        self.pause()
        self.advance()

    def restart(self):
        self.reset()
        self.play()

    def toggle_trail(self):
        state = "normal" if self.show_trail.get() else "hidden"
        self.canvas.itemconfigure("trail", state=state)

    def reset(self):
        self.run_id += 1
        self.playing = False
        self.busy = False
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        for tag in ("trail", "num", "knight", "shadow"):
            self.canvas.delete(tag)
        for (x, y) in self.squares:
            self.paint(x, y, "base")
        self.current = None
        self.step = 0

        sx, sy = self.center(*self.path[0])
        self.draw_knight(sx, sy)
        self.mark_visited(0)
        self.step = 1
        self.update_panel()

    def update_panel(self):
        total = len(self.path)
        self.progress_label.config(text=f"{self.step} / {total}")
        self.bar.coords(self.bar_fill, 0, 0, 210 * self.step / total, 8)
        done = self.step >= total
        if done:
            self.play_btn.config(text="Replay")
            self.status.config(text="Tour complete!" if total == 64 else "Finished")
        else:
            self.play_btn.config(text="Pause" if self.playing else "Play")
            self.status.config(text="")

    def run(self):
        self.play()
        self.root.mainloop()
