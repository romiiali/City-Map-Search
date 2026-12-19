"""
local_search_runs.py - run HC, SA and GA on the same map with 10 seeds (Member 3).

Run from the project folder:
    python experiments/local_search_runs.py

Every algorithm gets the SAME problem (same map, same start, same goal) and
the SAME seeds 0..9, so the comparison is fair and fully reproducible.

Output (in experiments/results/):
    local_search_runs.csv        one row per (algorithm, seed)    <- raw data
    local_search_summary.csv     one row per algorithm             <- for the report
    local_search_histories.json  best-cost history of every run    <- for the plot
    local_search_convergence.png convergence graph
"""
import csv
import json
import os
import statistics
import sys
import time

# Make "import problem" / "import algorithms..." work when run as a script.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from problem import CityMapProblem
from algorithms.ucs import ucs
from algorithms.hillclimbing import hill_climbing
from algorithms.simulatedAnnealing import simulated_annealing
from algorithms.genetic import genetic, is_valid_path
from algorithms.local_search_visualization import plot_convergence

SEEDS = list(range(10))          # the 10 fixed seeds: 0, 1, ..., 9
NUM_CITIES = 2000                # same map as main.py
MAP_SEED = 42
RESULTS_DIR = os.path.join(ROOT, "experiments", "results")

# name -> (function, parameters). HC and SA use Member 2's default values;
# GA uses the values chosen with experiments/ga_parameter_sweep.py.
ALGORITHMS = {
    "HC": (hill_climbing, dict(max_iters=20000, patience=2000, restarts=5, max_walk=8)),
    "SA": (simulated_annealing, dict(T0=60.0, alpha=0.9995, T_min=0.1,
                                     max_iters=50000, max_walk=8)),
    "GA": (genetic, dict(pop_size=100, generations=200, mutation_rate=0.5)),
}


def run_one(problem, function, params, seed):
    """Run one algorithm once. Returns (result_or_None, status, seconds).

    status is "ok", "invalid path" or "failed: <error>", so a crash or a
    wrong answer is never silently counted as a successful run.
    """
    start = time.perf_counter()
    try:
        result = function(problem, seed=seed, **params)
    except Exception as error:
        return None, f"failed: {type(error).__name__}: {error}", time.perf_counter() - start
    seconds = time.perf_counter() - start

    # Double-check the answer: valid route AND the reported cost is correct.
    if not is_valid_path(problem, result["path"]):
        return result, "invalid path", seconds
    if abs(problem.path_cost(result["path"]) - result["cost"]) > 1e-6:
        return result, "wrong cost", seconds
    return result, "ok", seconds


def run_experiments(problem, seeds=SEEDS, algorithms=ALGORITHMS, out_dir=RESULTS_DIR):
    os.makedirs(out_dir, exist_ok=True)
    optimum = ucs(problem)["cost"]          # exact optimum, used as a reference
    run_rows, summary_rows, histories = [], [], {}

    for name, (function, params) in algorithms.items():
        histories[name] = []
        ok_costs, ok_times, failed = [], [], 0

        for seed in seeds:
            result, status, seconds = run_one(problem, function, params, seed)
            print(f"{name} seed={seed}: {status}"
                  + (f", cost={result['cost']:.1f}, {seconds:.2f}s" if status == "ok" else ""))
            if status == "ok":
                ok_costs.append(result["cost"])
                ok_times.append(seconds)
                histories[name].append(result["history"])
            else:
                failed += 1
            run_rows.append({
                "algorithm": name, "seed": seed, "status": status,
                # Failed runs get EMPTY cells, never a made-up number.
                "cost": round(result["cost"], 2) if status == "ok" else "",
                "path_length": len(result["path"]) if status == "ok" else "",
                "iterations": len(result["history"]) if status == "ok" else "",
                "time_s": round(seconds, 4),
            })

        row = {"algorithm": name, "parameters": params,
               "runs_ok": len(ok_costs), "runs_failed": failed,
               "optimal_cost": round(optimum, 2)}
        if ok_costs:
            row.update({
                "best_cost": round(min(ok_costs), 2),
                "average_cost": round(statistics.mean(ok_costs), 2),
                "worst_cost": round(max(ok_costs), 2),
                "std_cost": round(statistics.pstdev(ok_costs), 2),
                "avg_gap_percent": round(100 * (statistics.mean(ok_costs) - optimum) / optimum, 2),
                "avg_time_s": round(statistics.mean(ok_times), 4),
                "total_time_s": round(sum(ok_times), 4),
            })
        summary_rows.append(row)

    # ---- save everything -------------------------------------------------
    write_csv(os.path.join(out_dir, "local_search_runs.csv"), run_rows)
    write_csv(os.path.join(out_dir, "local_search_summary.csv"), summary_rows)
    with open(os.path.join(out_dir, "local_search_histories.json"), "w") as f:
        json.dump({"optimum": optimum, "seeds": list(seeds), "histories": histories}, f)
    plot_convergence(histories, os.path.join(out_dir, "local_search_convergence.png"), optimum)
    return summary_rows


def write_csv(path, rows):
    columns = ["algorithm", "parameters", "runs_ok", "runs_failed", "best_cost",
               "average_cost", "worst_cost", "std_cost", "optimal_cost",
               "avg_gap_percent", "avg_time_s", "total_time_s"]
    if "seed" in rows[0]:                       # the per-run file
        columns = list(rows[0].keys())
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns, restval="")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    print("Building map...")
    problem = CityMapProblem(num_cities=NUM_CITIES, seed=MAP_SEED)
    print("Start:", problem.start, "-> Goal:", problem.goal, "\n")
    summary = run_experiments(problem)

    print(f"\n{'Algo':<6}{'Best':>9}{'Average':>10}{'Worst':>9}{'Avg time (s)':>14}{'OK/Fail':>10}")
    for r in summary:
        if r["runs_ok"]:
            print(f"{r['algorithm']:<6}{r['best_cost']:>9.1f}{r['average_cost']:>10.1f}"
                  f"{r['worst_cost']:>9.1f}{r['avg_time_s']:>14.3f}"
                  f"{str(r['runs_ok']) + '/' + str(r['runs_failed']):>10}")
        else:
            print(f"{r['algorithm']:<6}  all runs failed")
    print(f"Optimum (UCS): {summary[0]['optimal_cost']}")
    print("Results saved in", RESULTS_DIR)
