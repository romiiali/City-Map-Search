"""
ga_parameter_sweep.py - small parameter study for the Genetic Algorithm (Member 3).

Run from the project folder:
    python experiments/ga_parameter_sweep.py

"One-at-a-time" sweep: start from a base setting and change ONE parameter
at a time, so any difference in the results is caused by that parameter.
Every setting is run with the same 10 seeds on the same map.

Output: experiments/results/ga_parameter_sweep.csv
"""
import csv
import os
import statistics
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from problem import CityMapProblem
from algorithms.ucs import ucs
from algorithms.genetic import genetic, is_valid_path

SEEDS = list(range(10))
BASE = dict(pop_size=50, generations=200, mutation_rate=0.2)
SWEEP = {
    "pop_size": [20, 50, 100],
    "generations": [100, 200, 400],
    "mutation_rate": [0.05, 0.2, 0.5],
}
# After the one-at-a-time sweep: combine the values that helped.
COMBINED = [
    dict(pop_size=50, generations=400, mutation_rate=0.5),
    dict(pop_size=100, generations=200, mutation_rate=0.5),
]
OUT_FILE = os.path.join(ROOT, "experiments", "results", "ga_parameter_sweep.csv")


def main():
    problem = CityMapProblem(num_cities=2000, seed=42)
    optimum = ucs(problem)["cost"]
    rows = []
    # (label, parameters) for every setting we test
    settings = [(name, {**BASE, name: value})           # base, one value changed
                for name, values in SWEEP.items() for value in values]
    settings += [("combined", params) for params in COMBINED]

    for name, params in settings:
        costs, times = [], []
        for seed in SEEDS:
            t0 = time.perf_counter()
            result = genetic(problem, seed=seed, **params)
            times.append(time.perf_counter() - t0)
            assert is_valid_path(problem, result["path"])
            costs.append(result["cost"])
        rows.append({
            "changed": name, "pop_size": params["pop_size"],
            "generations": params["generations"],
            "mutation_rate": params["mutation_rate"],
            "best_cost": round(min(costs), 2),
            "average_cost": round(statistics.mean(costs), 2),
            "worst_cost": round(max(costs), 2),
            "times_optimal": sum(abs(c - optimum) < 1e-6 for c in costs),
            "avg_time_s": round(statistics.mean(times), 3),
        })
        r = rows[-1]
        print(f"{name:<14}pop={r['pop_size']:<4}gen={r['generations']:<4}"
              f"mut={r['mutation_rate']:<5} best={r['best_cost']:<8} avg={r['average_cost']:<8}"
              f" worst={r['worst_cost']:<8} optimal {r['times_optimal']}/10"
              f"  time={r['avg_time_s']}s")

    os.makedirs(os.path.dirname(OUT_FILE), exist_ok=True)
    with open(OUT_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nOptimum (UCS) = {optimum:.1f}.  Saved {OUT_FILE}")


if __name__ == "__main__":
    main()
