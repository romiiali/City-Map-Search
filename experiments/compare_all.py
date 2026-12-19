"""Compare every algorithm on the same map and save real measurements."""
import csv
import math
import statistics
import time
import tracemalloc
from pathlib import Path

from problem import CityMapProblem
from algorithms.bfs import bfs
from algorithms.dfs import dfs
from algorithms.ucs import ucs
from algorithms.ids import ids
from algorithms.greedy import greedy
from algorithms.astar import astar
from experiments.local_search_runs import ALGORITHMS, plot_convergence
from algorithms.summary_charts import plot_summary, plot_search_maps

OUT = Path(__file__).resolve().parent / "results"
SEARCHES = {
    "BFS": bfs, "DFS": dfs, "UCS": ucs, "IDS": ids,
    "Greedy-h1": lambda p: greedy(p, p.h1),
    "Greedy-h2": lambda p: greedy(p, p.h2),
    "A*-h1": lambda p: astar(p, p.h1),
    "A*-h2": lambda p: astar(p, p.h2),
}


def check_result(problem, result):
    path = result["path"]
    assert path and path[0] == problem.start and path[-1] == problem.goal
    assert len(set(path)) == len(path)
    assert all(b in problem.graph[a] for a, b in zip(path, path[1:]))
    assert math.isclose(problem.path_cost(path), result["cost"], abs_tol=1e-6)


def timed_run(problem, run):
    start = time.perf_counter()
    result = run(problem)
    seconds = time.perf_counter() - start
    check_result(problem, result)
    return result, seconds


def peak_memory(problem, run):
    # Separate run: tracing allocations slows down execution.
    tracemalloc.start()
    try:
        result = run(problem)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    check_result(problem, result)
    return peak / 1024


def save_csv(filename, rows):
    with (OUT / filename).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def compare(problem):
    OUT.mkdir(parents=True, exist_ok=True)
    results, rows, runs, summaries, histories = {}, [], [], [], {}
    for name, run in SEARCHES.items():
        print("Running", name, flush=True)
        result, seconds = timed_run(problem, run)
        peak = peak_memory(problem, run)
        results[name] = result
        rows.append(dict(algorithm=name, cost=result["cost"], time_s=seconds,
                         peak_kib=peak, generated=result["nodes_generated"],
                         expanded=result["nodes_expanded"], frontier=result["max_frontier"],
                         population="", optimal_hits=0, trials=1,
                         cost_optimal="", guaranteed_optimal="yes" if name in ("UCS", "A*-h1", "A*-h2") else "no",
                         complete="yes"))
    optimum = results["UCS"]["cost"]
    for row in rows:
        hit = math.isclose(row["cost"], optimum, abs_tol=1e-6)
        row["optimal_hits"] = int(hit)
        row["cost_optimal"] = "yes" if hit else "no"
    for name in ("A*-h1", "A*-h2"):
        assert math.isclose(results[name]["cost"], optimum, abs_tol=1e-6)

    for name, (function, params) in ALGORITHMS.items():
        costs, times = [], []
        histories[name] = []
        best_result = None
        for seed in range(10):
            result, seconds = timed_run(problem, lambda p: function(p, seed=seed, **params))
            costs.append(result["cost"])
            times.append(seconds)
            histories[name].append(result["history"])
            if best_result is None or result["cost"] < best_result["cost"]:
                best_result = result
            runs.append(dict(algorithm=name, seed=seed, cost=result["cost"],
                             time_s=seconds, iterations=len(result["history"]),
                             path_length=len(result["path"])))
            print(f"{name} seed {seed}: cost={result['cost']:.1f}", flush=True)
        peak = peak_memory(problem, lambda p: function(p, seed=0, **params))
        hits = sum(math.isclose(c, optimum, abs_tol=1e-6) for c in costs)
        rows.append(dict(algorithm=name, cost=statistics.mean(costs), time_s=statistics.mean(times),
                         peak_kib=peak, generated="", expanded="", frontier="",
                         population=params.get("pop_size", ""), optimal_hits=hits, trials=10,
                         cost_optimal="yes" if hits == 10 else "no", guaranteed_optimal="no",
                         complete="yes (connected map)"))
        summaries.append(dict(algorithm=name, runs=10, best_cost=min(costs),
                              average_cost=statistics.mean(costs), worst_cost=max(costs),
                              best_time_s=min(times), average_time_s=statistics.mean(times),
                              worst_time_s=max(times), optimal_hits=hits))
        results[name] = best_result

    save_csv("comparison.csv", rows)
    save_csv("local_search_runs.csv", runs)
    save_csv("local_search_summary.csv", summaries)
    import json
    with (OUT / "local_search_histories.json").open("w") as f:
        json.dump(dict(optimum=optimum, seeds=list(range(10)), histories=histories), f)
    with (OUT / "paths.json").open("w") as f:
        json.dump({name: r["path"] for name, r in results.items()}, f, indent=2)
    plot_summary(rows, optimum, OUT / "summary.png")
    plot_search_maps(problem, results, list(SEARCHES)[:4], OUT / "phase1_maps.png")
    plot_search_maps(problem, results, list(SEARCHES)[4:], OUT / "informed_maps.png")
    plot_convergence(histories, OUT / "local_search_convergence.png", optimum)
    return rows


def print_table(rows):
    print("\nAlgorithm     Cost      Time (s)  Peak KiB  Optimal runs  Complete")
    for r in rows:
        hits = f"{r['optimal_hits']}/{r['trials']}"
        print(f"{r['algorithm']:12} {r['cost']:8.1f} {r['time_s']:10.5f}"
              f" {r['peak_kib']:9.1f} {hits:>12}  {r['complete']}")
    print("Local search: cost/time are 10-seed means; memory measured at seed 0.")
    print("Results saved in", OUT)


if __name__ == "__main__":
    print_table(compare(CityMapProblem(num_cities=2000, seed=42)))
