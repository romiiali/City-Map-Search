"""Run the minimax traffic bonus independently of the nine-algorithm test."""
import json
from pathlib import Path
from problem import CityMapProblem
from algorithms.minimax import minimax


def main():
    problem = CityMapProblem(num_cities=2000, seed=42)
    result = minimax(problem)
    print("Start:", problem.start, "| Goal:", problem.goal)
    print("Normal cheapest route:", round(result["normal_cost"], 2))
    print("Worst traffic road:", result["road"])
    print("Best response under worst traffic:", round(result["worst_cost"], 2))
    print("Response route:", " -> ".join(result["path"]))
    print("Traffic scenarios checked:", len(result["scenarios"]))
    out = Path("experiments/results/minimax.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
