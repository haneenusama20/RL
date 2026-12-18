ACTIONS = ["Up", "Down", "Left", "Right"]
ACTION_ARROWS = {
    "Up": "↑",
    "Down": "↓",
    "Left": "←",
    "Right": "→",
}
Movement = {
    "Up": (-1, 0),
    "Down": (1, 0),
    "Left": (0, -1),
    "Right": (0, 1),
}
# 70% el etgah el sa7 w 10% kol etgah tany
PROBS = {
    "Up": [("Up", 0.7), ("Down", 0.1), ("Left", 0.1), ("Right", 0.1)],
    "Down": [("Down", 0.7), ("Up", 0.1), ("Left", 0.1), ("Right", 0.1)],
    "Right": [("Right", 0.7), ("Left", 0.1), ("Down", 0.1), ("Up", 0.1)],
    "Left": [("Left", 0.7), ("Right", 0.1), ("Down", 0.1), ("Up", 0.1)],
}
discountfactor = 0.95

# grid test 
# .  = cell 3ady 
# #  = wall 
# R1 / R2 = terminals
LAYOUT = """
.  .  .  .  R1
.  #  .  .  .
.  .  .  #  .
.  .  .  .  .
.  .  .  .  R2
"""
# reward el cell el 3adya (bya5odha lama yseebha)
STEP_REWARD = 0.0


class GridWorld:
    # bya5od R1 w R2 w el layout, w option mkan r1 w r2  
    def __init__(self, r1: float, r2: float, 
                 layout: str = LAYOUT,
                 r1_pos: tuple[int, int] | None = None, 
                 r2_pos: tuple[int, int] | None = None,
                 step_reward: float = STEP_REWARD):
        rows = [line.split() for line in layout.strip().splitlines()]
        self.rows = len(rows)
        self.cols = len(rows[0])
        self.walls: set[tuple[int, int]] = set()
        found: dict[str, tuple[int, int]] = {}
        for r, line in enumerate(rows):
            if len(line) != self.cols:
                raise ValueError(f"row {r} has {len(line)} cells, expected {self.cols}")
            for c, ch in enumerate(line):
                if ch == "#":
                    self.walls.add((r, c))
                elif ch in ("R1", "R2"):
                    found[ch] = (r, c)
                elif ch != ".":
                    raise ValueError(f"unknown cell {ch!r} at {(r, c)}")
        self.r1_pos = r1_pos or found.get("R1")
        self.r2_pos = r2_pos or found.get("R2")
        if self.r1_pos is None or self.r2_pos is None:
            raise ValueError("R1 AND R2 ARE NOT IN LAYOUT AND NOT IN ARGUMENTS ")
        for p in (self.r1_pos, self.r2_pos):
            if not self.is_valid(*p):
                raise ValueError(f"POINT {p} IS OUTSIDE OR A WALL")
        if self.r1_pos == self.r2_pos:
            raise ValueError("R1 AND R2 CANT BE THE SAME")
        self.r1, self.r2 = r1, r2
        self.step_reward = step_reward
        self.gamma = discountfactor

    # gowa el grid w msh wall
    def is_valid(self, r: int, c: int) -> bool:
        return 0 <= r < self.rows and 0 <= c < self.cols and (r, c) not in self.walls

    def is_terminal(self, state: tuple[int, int]) -> bool:
        return state in (self.r1_pos, self.r2_pos)

    # el reward el bya5odha lama yseeb el state
    def get_reward(self, state: tuple[int, int]) -> float:
        if state ==self.r1_pos:
            return self.r1
        if state ==self.r2_pos:
            return self.r2
        return self.step_reward

    # kol el states (kol 7aga ma3ada el walls)
    def states(self) -> list[tuple[int, int]]:
        return [(r, c) for r in range(self.rows) for c in range(self.cols) if (r, c) not in self.walls]

    # el action el sa7 fe kol state+  terminal = Exit 
    def actions(self, state: tuple[int, int]) -> list[str]:
        return [] if self.is_terminal(state) else ACTIONS

    # haraka mn 8ier random lw = heta 2o2af 
    def step(self, state: tuple[int, int], action: str) -> tuple[int, int]:
        r, c = state
        mr, mc = Movement[action]
        newr, newc = r + mr, c + mc
        if self.is_valid(newr, newc):
            return newr, newc
        return r, c

    # list (probability, next_state) + ADD lma yewsalo f nafs el heta
    def get_transitions(self, state: tuple[int, int], action: str) -> list[tuple[float, tuple[int, int]]]:
        if self.is_terminal(state):
            return []
        e: dict[tuple[int, int], float] = {}
        for a, p in PROBS[action]:
            ns = self.step(state, a)
            e[ns] = e.get(ns, 0) + p
        return [(p, ns) for ns, p in e.items()]

    # lel ui 3shan yeb2a shaklo cute
    def terminals(self) -> dict[tuple[int, int], tuple[str, float]]:
        return {self.r1_pos: ("R1", self.r1), self.r2_pos: ("R2", self.r2)}
    def rewards(self) -> dict[tuple[int, int], float]:
        return {s: self.step_reward for s in self.states() if not self.is_terminal(s)}


# labelsss 
def _cell(world: GridWorld, s: tuple[int, int], normal: str) -> str:
    if s in world.walls:
        return "####"
    if s == world.r1_pos:
        return f"R1={world.r1:g}"
    if s == world.r2_pos:
        return f"R2={world.r2:g}"
    return normal


# el values f grid
def print_values(world: GridWorld, V: dict[tuple[int, int], float]) -> None:
    for r in range(world.rows):
        print(" ".join(f"{_cell(world, (r, c), f'{V.get((r, c), 0):.2f}'):>8}" for c in range(world.cols)))


# policy =  arow
def print_policy(world: GridWorld, policy: dict[tuple[int, int], str]) -> None:
    for r in range(world.rows):
        print(" ".join(f"{_cell(world, (r, c), ACTION_ARROWS.get(policy.get((r, c)), '?')):>8}" for c in range(world.cols)))


# ------ TESTTT-------
if __name__ == "__main__":
    w = GridWorld(100, 110)
    print(f"grid {w.rows}x{w.cols}, walls {sorted(w.walls)}, R1 at {w.r1_pos}, R2 at {w.r2_pos}")
    for s in w.states():
        for a in w.actions(s):
            total = sum(p for p, _ in w.get_transitions(s, a))
            assert abs(total - 1) < 1e-9, (s, a, total)
    assert w.get_transitions(w.r1_pos, "Up") == []
    print("(0,0) Up   ->", w.get_transitions((0, 0), "Up"))
    print("(1,0) Right->", w.get_transitions((1, 0), "Right"))
    print_policy(w, {s: "Up" for s in w.states()})
    print("all checks passed")
