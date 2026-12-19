"""Small HC/SA parameter comparison; the final benchmark uses 10 seeds."""
import csv
import statistics
from pathlib import Path
from problem import CityMapProblem
from experiments.local_search_runs import ALGORITHMS


def main():
    problem = CityMapProblem(num_cities=2000, seed=42)
    rows = []
    for name, parameter, values in [("HC", "patience", [500, 2000, 5000]),
                                    ("SA", "T0", [5.0, 20.0, 60.0])]:
        function, defaults = ALGORITHMS[name]
        for value in values:
            params = dict(defaults)
            params[parameter] = value
            results = [function(problem, seed=s, **params) for s in range(3)]
            costs = [r["cost"] for r in results]
            row = dict(algorithm=name, parameter=parameter, value=value, seeds="0-2",
                       best_cost=min(costs), mean_cost=statistics.mean(costs),
                       worst_cost=max(costs), mean_time_s=statistics.mean(r["time"] for r in results))
            print(row, flush=True)
            rows.append(row)
    path = Path("experiments/results/hc_sa_tuning.csv")
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
