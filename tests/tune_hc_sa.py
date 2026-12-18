import heapq
import os
import statistics as st
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from problem import CityMapProblem
from algorithms.localsearch import avg_move_delta
from algorithms.hill_climbing import hill_climbing
from algorithms.simulated_annealing import simulated_annealing

SEEDS = range(10)
problem = CityMapProblem(num_cities=2000, seed=42)


def optimum(p):
    dist, pq = {p.start: 0}, [(0, p.start)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == p.goal:
            return d
        if d > dist[u]:
            continue
        for _, v, c in p.successors(u):
            if d + c < dist.get(v, 1e18):
                dist[v] = d + c
                heapq.heappush(pq, (d + c, v))


opt, delta, rows = optimum(problem), avg_move_delta(problem), []


def sweep(title, algo, base, name, values):
    for v in values:
        runs = [algo(problem, seed=s, **{**base, name: v}) for s in SEEDS]
        c = [r["cost"] for r in runs]
        rows.append((title, f"{name}={v}", min(c), st.mean(c), max(c),
                     st.mean(r["time"] for r in runs)))


HC = dict(max_iters=20000, patience=2000, restarts=5, max_walk=8)
SA = dict(T0=60.0, alpha=0.9995, T_min=0.1, max_iters=200000, max_walk=8)

sweep("HC", hill_climbing, HC, "patience", [500, 2000, 5000])
sweep("HC", hill_climbing, HC, "restarts", [1, 5, 20])
sweep("HC", hill_climbing, HC, "max_walk", [4, 8, 12])
sweep("SA", simulated_annealing, SA, "T0", [5.0, 20.0, 60.0])
sweep("SA", simulated_annealing, SA, "alpha", [0.999, 0.9995, 0.9999])
sweep("SA", simulated_annealing, SA, "max_walk", [4, 8, 12])

out = [f"Optimum (Dijkstra) = {opt:.1f}; avg |delta| of a random move = {delta:.1f}\n",
       "| Algo | Parameter | Best | Average | Worst | Avg time (s) |",
       "|---|---|---|---|---|---|"]
for a, p, b, m, w, t in rows:
    out.append(f"| {a} | {p} | {b:.1f} | {m:.1f} | {w:.1f} | {t:.2f} |")
print("\n".join(out))
open("parameter_table.md", "w").write("\n".join(out) + "\n")