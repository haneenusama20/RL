import random
from world import GridWorld

def random_policy(world: GridWorld, seed=None):
    # random seed 3shan y generate random policy m3 kol run
    if seed is not None:
        random.seed(seed)
    policy = {}
    for s in world.states():
        if world.is_terminal(s):
            policy[s] = "Exit"
        else:
            policy[s] = random.choice(world.actions(s))
    return policy


def policy_evaluation(world: GridWorld, policy, theta=1e-6, max_iter=10000):
    V = {s: 0.0 for s in world.states()}
    # terminal values fixed during whole iteration 
    V[world.r1_pos] = world.r1
    V[world.r2_pos] = world.r2

    # 0.95 from world.py
    gamma = world.gamma                 

    for _ in range(max_iter):
        delta = 0.0
        for s in world.states():
            if world.is_terminal(s):
                continue
            a = policy[s]
            q = world.get_reward(s)  # reward for LEAVING s            
            for p, ns in world.get_transitions(s, a):
                q += gamma * p * V[ns]
            delta = max(delta, abs(q - V[s]))
            # Bellman
            V[s] = q
        if delta < theta:
            break
    return V

def policy_improvement(world: GridWorld, V):
    gamma = world.gamma
    new_policy = {}
    for s in world.states():
        if world.is_terminal(s):
            new_policy[s] = "Exit"
            continue
        best_a, best_q = None, float("-inf")
        for a in world.actions(s):
            q = world.get_reward(s)
            for p, ns in world.get_transitions(s, a):
                q += gamma * p * V[ns]
            if q > best_q + 1e-12:
                best_q, best_a = q, a
        new_policy[s] = best_a
    return new_policy

def policy_iteration(world: GridWorld, seed=None, verbose=False):
    policy = random_policy(world, seed=seed)
    iterations = 0

    while True:
        iterations += 1
        V = policy_evaluation(world, policy)
        new_policy = policy_improvement(world, V)

        stable = all(
            policy[s] == new_policy[s]
            for s in world.states() if not world.is_terminal(s)
        )
        policy = new_policy

        if verbose:
            print(f"  [PI] iter {iterations}: "
                  f"{'stable' if stable else 'improving...'}")
        if stable:
            break

    return V, policy
