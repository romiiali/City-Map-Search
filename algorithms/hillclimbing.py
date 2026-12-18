"""hill_climbing.py - first-choice hill climbing + random restarts."""
import math
import random
import time

from algorithms.localsearch import random_path, neighbour, make_result


def hill_climbing(problem, seed=0, max_iters=20000, patience=2000,
                  restarts=5, max_walk=8):
    rng = random.Random(seed)
    t0 = time.perf_counter()
    best, best_cost, history = None, math.inf, []

    for _ in range(restarts):
        cur = random_path(problem, rng)
        cur_cost = problem.path_cost(cur)
        stuck = 0
        if cur_cost < best_cost:
            best, best_cost = cur, cur_cost
        for _ in range(max_iters):
            cand = neighbour(problem, cur, rng, max_walk)
            cand_cost = problem.path_cost(cand)
            if cand_cost < cur_cost:              # only accept improvements
                cur, cur_cost, stuck = cand, cand_cost, 0
                if cur_cost < best_cost:
                    best, best_cost = cur, cur_cost
            else:
                stuck += 1
                if stuck >= patience:             # local optimum -> restart
                    break
            history.append(best_cost)

    return make_result(problem, best, history, time.perf_counter() - t0, seed,
                       iterations=len(history))