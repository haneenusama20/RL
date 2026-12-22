
def q_value(world, V, state, action):
    total = 0.0
    for prob, next_state in world.get_transitions(state, action): # get_transitiong gowaha probabilities fa bn7sb el weighted values 
        total += prob * V[next_state]
    return world.get_reward(state) + world.gamma * total   # reward when LEAVING


def value_iteration(world, threshold=1e-6):
    # values el terminal SABTA
    V = {s: 0.0 for s in world.states()}
    V[world.r1_pos] = world.r1
    V[world.r2_pos] = world.r2

    while True:
        new_V = dict(V)
        biggest_change = 0.0
        for s in world.states():
            if world.is_terminal(s):
                continue
            best = max(q_value(world, V, s, a) for a in world.actions(s)) #bngeb value el cell l ahsn action, el max btgble ahsn action mn el 4 considering el probabilities
            new_V[s] = best
            biggest_change = max(biggest_change, abs(best - V[s]))
        V = new_V
        if biggest_change < threshold:
            break

    policy = {}
    for s in world.states():
        if not world.is_terminal(s):
            best_action = None
            best_score = -999999
            for a in world.actions(s):
                score = q_value(world, V, s, a)
                if score > best_score:
                    best_score = score
                    best_action = a
            policy[s] = best_action
    return V, policy