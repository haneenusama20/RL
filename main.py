import sys

from world import GridWorld, print_policy, print_values

CASES = {
    "Case1": {"R1": 100,"R2": 110},
    "Case2": {"R1": 10,"R2": 100},
    "Case3": {"R1": 1,"R2": 10},
    "Case4": {"R1": 10,"R2": 15},
}

## KONT B TEST F LMA EL FILES EL BA2YA TE5LS DAH MSH ME7TAGINO
try:
    from value_iteration import value_iteration
except ImportError:
    value_iteration = None
try:
    from policy_iteration import policy_iteration
except ImportError:
    policy_iteration = None


# RUN EL CASSES W SHA8AL EL POLICY W YERG3 EL VALS
def run_case(name: str, r1:float,r2:float) -> None:
    world = GridWorld(r1, r2)
    print(f"\n===== {name}: R1 = {r1}, R2 = {r2} =====")
    if value_iteration is None:
        print("value_iteration.py not ready yet")
        return
    V, policy = value_iteration(world)
    print("\nValues:")
    print_values(world, V)
    print("\nPolicy (value iteration):")
    print_policy(world, policy)
    if policy_iteration is not None:
        pi_policy = policy_iteration(world)[1]
        same = all(pi_policy.get(s) == policy.get(s) for s in world.states() if not world.is_terminal(s))
        print(f"\nsame policy: {same}")
        if not same:
            print_policy(world, pi_policy)


# btfta7 el ui b el case el enta 3ayzo (default case 1)
def open_ui(case: str = "Case1") -> None:
    from ui import RLGrid

    def solve(r1, r2, terminals):
        pos = {n: p for p, (n, _) in terminals.items()}
        return value_iteration(GridWorld(r1, r2, r1_pos=pos["R1"], r2_pos=pos["R2"]))
    world = GridWorld(CASES[case]["R1"] , CASES[case]["R2"])
    values , policy = value_iteration(world)
    RLGrid(values , policy , terminals=world.terminals() , walls=world.walls ,
           rewards=world.rewards() , solve=solve, rows=world.rows, cols=world.cols,
           title=f"R1 = {world.r1}   R2 = {world.r2}").run()


if __name__ == "__main__":
    for name, case in CASES.items():
        run_case(name, case["R1"], case["R2"])
    # 3shan lw msh 3ayzin ui :)
    # python main.py --ui 3  => yefta7 el ui b case 3
    if "--ui" in sys.argv and value_iteration is not None:
        i = sys.argv.index("--ui")
        n = sys.argv[i + 1] if len(sys.argv) > i + 1 else "1"
        if f"Case{n}" not in CASES:
            print(f"no case {n}, choose 1-{len(CASES)}")
        else:
            open_ui(f"Case{n}")
