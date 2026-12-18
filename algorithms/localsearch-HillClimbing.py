"""
localsearch.py - shared local-search setup (used by HC, SA and GA).

    Solution  : a complete simple path [start, ..., goal] (no repeated city,
                every consecutive pair is a real road).
    Objective : total road distance -> problem.path_cost(path)  (minimise).
    Initial   : random_path(problem, rng)  (randomised DFS, start -> goal).
    Neighbour : "segment re-route" move. Pick a city path[i], take a short
                random walk from it (never touching cities used up to i)
                until it lands on a later city path[j]; replace path[i..j]
                by the walk. A walk of length 0 (path[i] directly connected
                to path[j]) is the "shortcut" move.
"""
import random


def random_path(problem, rng):
    start, goal = problem.initial_state(), problem.goal
    stack, parent = [start], {start: None}
    while stack:
        s = stack.pop()
        if s == goal:
            break
        nbrs = list(problem.actions(s))
        rng.shuffle(nbrs)
        for n in nbrs:
            if n not in parent:
                parent[n] = s
                stack.append(n)
    path, s = [], goal
    while s is not None:
        path.append(s)
        s = parent[s]
    return path[::-1]


def neighbour(problem, path, rng, max_walk=8):
    i = rng.randrange(len(path) - 1)
    before = set(path[:i + 1])
    later = {c: k for k, c in enumerate(path) if k > i}
    walk, cur = [], path[i]
    for _ in range(max_walk):
        options = [n for n in problem.actions(cur)
                   if n not in before and n not in walk]
        if not options:
            return path
        cur = rng.choice(options)
        if cur in later:
            j = later[cur]
            return path[:i + 1] + walk + path[j:]
        walk.append(cur)
    return path


def remove_loops(path):
    out, pos = [], {}
    for c in path:
        if c in pos:
            for d in out[pos[c] + 1:]:
                del pos[d]
            out = out[:pos[c] + 1]
        else:
            pos[c] = len(out)
            out.append(c)
    return out


def make_result(problem, path, history, seconds, seed, **extra):
    """Shared result dict: phase-1 style keys + history and seed."""
    return {"path": path, "cost": problem.path_cost(path), "time": seconds,
            "history": history, "seed": seed, **extra}


def avg_move_delta(problem, seed=0, samples=2000, max_walk=8):
    """Average |cost change| of a random move that changes the path.
    Used to justify the SA start temperature T0."""
    rng = random.Random(seed)
    deltas = []
    while len(deltas) < samples:
        p = random_path(problem, rng)
        c = problem.path_cost(p)
        for _ in range(50):
            q = neighbour(problem, p, rng, max_walk)
            if q != p:
                deltas.append(abs(problem.path_cost(q) - c))
    return sum(deltas) / len(deltas)