import random

from textual.app import App, ComposeResult
from textual.color import Color
from textual.containers import Grid, Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Input, RichLog, Static
# hagat el  alo 3aleha w el directions
ARROWS = {
   "Up": "↑", 
    "Down": "↓", 
    "Left": "←", 
    "Right": "→"
}
MOVES = {
    "Up": (-1, 0),
     "Down": (1, 0), 
     "Left": (0, -1), 
     "Right": (0, 1)}
SLIPS = {
   "Up": [("Up", 0.7), ("Down", 0.1), ("Left", 0.1), ("Right",0.1)],
    "Down": [("Down", 0.7), ("Up", 0.1), ("Left", 0.1), ("Right",0.1)],
    "Right": [("Right", 0.7), ("Left", 0.1), ("Down", 0.1), ("Up",0.1)],
    "Left": [("Left", 0.7), ("Right", 0.1), ("Down", 0.1), ("Up",0.1)],
}
GAMMA = 0.95
# 23la rakam w 22l rakam
LOW = Color(120, 20, 10)
HIGH = Color(255, 170, 0)


# el probability 2no yet7rk fen 3la hasb el action el ma3ah
def move_probs(state, action, walls, rows=5, cols=5):
    result = {}
    for a , p in SLIPS[action]:
        dr , dc = MOVES[a]
        r , c = state[0] + dr, state[1] + dc
        if not (0 <= r< rows and 0<= c < cols) or (r , c) in walls:
            r, c = state
        result[(r, c)] = result.get((r, c), 0) + p
    return [(p, s) for s, p in result.items()]


class RLGrid(App):
    CSS_PATH = "ui.css"
    TITLE = "GRID WORLD"
    AUTO_FOCUS = None
    # keys
    BINDINGS = [
        ("space", "pause", "Pause"),
        ("n", "step", "Step"),
        ("r", "reset", "Reset"),
        ("q", "quit", "Quit"),
    ]

    def __init__(self, values, policy, terminals=None, walls=None,
                 transitions=None, rewards=None, solve=None, rows=5, cols=5, title=""):
        super().__init__()

        self.values = values
        self.policy = policy
        self.terminals = terminals or {}
        self.walls = walls or set()
        self.rewards = rewards or {}
        self.transitions = transitions or (lambda s, a: move_probs(s, a, self.walls, rows, cols))
        self.solve = solve
        self.rows, self.cols = rows , cols
        self.case_title = title
        self.paused = True
        self.episode = 0
        self.new_episode()

    # kol el amaken el fadya 3shan bardo lma ye random ye5tar mkan fadi 
    def free_cells(self):
        return [(r, c) for r in range(self.rows) for c in range(self.cols)
                if (r, c) not in self.walls and (r, c) not in self.terminals]

    #return el reward delwa2ti kam
    def reward_of(self, name):
        for n, reward in self.terminals.values():
            if n == name:
                return reward
        return 0

    # makan R1 aw R2 3ala el grid (row, col)
    def pos_of(self, name):
        for pos, (n, _) in self.terminals.items():
            if n == name:
                return pos
        return None

    # bt7wel "row,col" l (row, col) w tet2aked eno gowa el grid w msh wall
    def parse_pos(self, text):
        r, c = (int(x) for x in text.replace(" ", "").split(","))
        if not (0 <= r < self.rows and 0 <= c < self.cols) or (r, c) in self.walls:
            raise ValueError
        return r, c

    # el shakl grid 3la ganb w el log 3l ganb el tani
    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            with Vertical(id="left"):
                yield Static(self.case_title, id="title")
                with Grid(id="board"):
                    for r in range(self.rows):
                        for c in range(self.cols):
                            yield Static(id=f"cell-{r}-{c}", classes="cell")
            with Vertical(id="right"):
                with Horizontal(id="inputs"):
                    yield Input(f"{self.reward_of('R1'):g}", placeholder="R1", type="number", id="r1")
                    yield Input(f"{self.reward_of('R2'):g}", placeholder="R2", type="number", id="r2")
                    yield Button("RUN", id="run")
                with Horizontal(id="positions"):
                    p1, p2 = self.pos_of("R1"), self.pos_of("R2")
                    yield Input(f"{p1[0]},{p1[1]}", placeholder="R1 row,col", id="p1")
                    yield Input(f"{p2[0]},{p2[1]}", placeholder="R2 row,col", id="p2")
                with Horizontal(id="controls"):
                    yield Button("START", id="start")
                    yield Button("STEP", id="step")
                    yield Button("RESET", id="reset")
                yield Static(id="stats")
                yield RichLog(id="log", markup=True)
        yield Footer()

# start grid start timer 
    def on_mount(self):
        self.paint()
        self.draw()
        self.set_interval(0.5, self.tick)

    # yelawen el cell : heta 2swd olayel mn 27mr l asfar
    def paint(self):
        free = self.free_cells()
        vals = [self.values.get(s, 0) for s in free]
        lo, hi = min(vals), max(vals)
        for r in range(self.rows):
            for c in range(self.cols):
                cell = self.query_one(f"#cell-{r}-{c}")
                cell.remove_class("wall", "terminal")
                cell.styles.background = None
                if (r, c) in self.walls:
                    cell.add_class("wall")
                elif (r, c) in self.terminals:
                    cell.add_class("terminal")
                else:
                    t = (self.values.get((r, c), 0) - lo) / ((hi - lo) or 1)
                    cell.styles.background = LOW.blend(HIGH, t)

    # sahm = policy + valuew + @= agent + stats
    def draw(self):
        for r in range(self.rows):
            for c in range(self.cols):
                s = (r, c)
                cell = self.query_one(f"#cell-{r}-{c}")
                cell.set_class(s == self.agent, "agent")
                me = "@ " if s == self.agent else ""
                if s in self.walls:
                    cell.update("XXX")
                elif s in self.terminals:
                    name, reward = self.terminals[s]
                    cell.update(f"{me}{name}\n{reward:g}")
                else:
                    arrow = ARROWS.get(self.policy.get(s), "?")
                    cell.update(f"{me}{arrow}\n{self.values.get(s, 0):.2f}")
        status = "PAUSED" if self.paused else "RUNNING"
        self.query_one("#stats").update(
            f"{status}\n\nepisode  {self.episode}\nposition {self.agent}\n"
            f"steps    {self.steps}\nreturn   {self.ret:.2f}"
        )
        self.query_one("#start").label = "START" if self.paused else "PAUSE"

    # yebtedi  tani mn mkan random 
    def new_episode(self):
        self.episode += 1
        self.agent = random.choice(self.free_cells())
        self.steps = 0
        self.ret = 0.0

    def write_log(self, msg):
        self.query_one("#log").write(msg)

    # run = new r1 \ r2
    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "run":
            self.apply_numbers()
        elif event.button.id == "start":
            self.action_pause()
        elif event.button.id == "step":
            self.action_step()
        elif event.button.id == "reset":
            self.action_reset()
        self.set_focus(None)

    # input = enter 
    def on_input_submitted(self, event: Input.Submitted):
        self.apply_numbers()

    # ya5od rewards mn el grid 
    def apply_numbers(self):
        try:
            r1 =float(self.query_one("#r1").value)
            r2 =float(self.query_one("#r2").value)

        except ValueError:
            self.write_log ("[red]R1 AND R2 ARE INCORRECT")
            return


        # el amaken el gdeeda bta3et R1 w R2
        try:
            p1 = self.parse_pos(self.query_one("#p1").value)
            p2 = self.parse_pos(self.query_one("#p2").value)
        except ValueError:
            self.write_log ("[red]POSITIONS ARE INCORRECT (row,col 0-4, not a wall)")
            return

        if p1 == p2:
            self.write_log ("[red]R1 AND R2 CANT BE IN THE SAME CELL")
            return

        self.terminals = {p1:("R1" , r1 ), p2: ("R2", r2)}
        if self.solve:
            self.values, self.policy = self.solve(r1, r2, self.terminals)
        else:
            self.write_log ("[orange1]NO SOLVE POLICY WONT CHANGE ")

        self.case_title = f"R1 = {r1:g}   R2 = {r2:g}"
        self.query_one("#title").update(self.case_title)
        self.write_log(f"[b yellow]NEW: R1={r1:g} at {p1}  R2={r2:g} at {p2}[/]")
        self.episode = 0
        self.new_episode()
        self.paint()
        self.draw()
        self.set_focus(None)

    def action_step(self):
        # el log plus el haraka el haye3mlha
        s = self.agent
        if s in self.terminals:
            name, reward = self.terminals[s]
            self.ret += GAMMA ** self.steps * reward
            self.write_log(f"[b yellow]EXIT {name} +{reward:g}  return {self.ret:.2f}[/]")
            self.new_episode()
            self.draw()
            return
        action = self.policy.get(s)
        if action not in MOVES:
            return
        self.ret += GAMMA ** self.steps * self.rewards.get(s, 0)
        options = self.transitions(s, action)
        nxt = random.choices([n for _, n in options], weights=[p for p, _ in options])[0]
        aimed = (s[0] + MOVES[action][0], s[1] + MOVES[action][1])

        if nxt == aimed:
            self.write_log(f"{s} {ARROWS[action]} {nxt}")
        elif nxt == s:
            self.write_log(f"[orange1]{s} {ARROWS[action]} wall[/]")
        else:
            self.write_log(f"[red]{s} {ARROWS[action]} {nxt} slip[/]")
        self.agent = nxt
        self.steps += 1
        self.draw()


    def tick(self):
        if not self.paused:
            self.action_step()
    # pause
    def action_pause(self):

        self.paused = not self.paused
        self.draw()
    # reset
    def action_reset(self):
        self.episode -= 1
        self.new_episode()
        self.draw()


# -------- DEMOOO -----------#
def demo_solve(r1, r2, terminals, walls):
    ends = {pos: (r1 if name == "R1" else r2) for pos, (name, _) in terminals.items()}
    cells = [(r, c) for r in range(5) for c in range(5) if (r, c) not in walls]
    V = {s: ends.get(s, 0.0) for s in cells}
    for _ in range(500):
        V = {s: ends[s] if s in ends else GAMMA * max(
            sum(p * V[n] for p, n in move_probs(s, a, walls)) for a in MOVES) for s in cells}
    policy = {s: max(MOVES, key=lambda a: sum(p * V[n] for p, n in move_probs(s, a, walls)))
              for s in cells if s not in ends}
    return V, policy


if __name__ == "__main__":
    terminals = {(0, 4): ("R1", 10), (4, 4): ("R2", 15)}
    walls = {(1, 1), (2, 3)}
    solve = lambda r1, r2, t: demo_solve(r1, r2, t, walls)
    values, policy = solve(10, 15, terminals)
    RLGrid(values, policy, terminals=terminals, walls=walls, solve=solve,
           title="R1 = 10   R2 = 15").run()
