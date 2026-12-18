"""simulated_annealing.py - SA, geometric cooling T_k = T0 * alpha**k."""
import math
import random
import time

from algorithms.localsearch import random_path, neighbour, make_result


def simulated_annealing(problem, seed=0, T0=60.0, alpha=0.9995,
                        T_min=0.1, max_iters=50000, max_walk=8):
    rng = random.Random(seed)
    t0 = time.perf_counter()
    cur = random_path(problem, rng)
    cur_cost = problem.path_cost(cur)
    best, best_cost = cur, cur_cost
    history, T = [], T0

    for _ in range(max_iters):
        if T < T_min:
            break
        cand = neighbour(problem, cur, rng, max_walk)
        delta = problem.path_cost(cand) - cur_cost
        if delta < 0 or rng.random() < math.exp(-delta / T):
            cur, cur_cost = cand, cur_cost + delta
            if cur_cost < best_cost:
                best, best_cost = cur, cur_cost
        history.append(best_cost)
        T *= alpha

    return make_result(problem, best, history, time.perf_counter() - t0, seed,
                       iterations=len(history), T_final=T)