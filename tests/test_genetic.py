"""
test_genetic.py - checks for the GA, the experiment runner and the plot (Member 3).

Run from the project folder:
    python tests/test_genetic.py

Uses a SMALL map (60 cities) so everything runs in a few seconds.
"""
import csv
import os
import random
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from problem import CityMapProblem
from algorithms.localsearch import random_path, neighbour
from algorithms.genetic import genetic, crossover, fitness, is_valid_path
from experiments.local_search_runs import run_experiments, ALGORITHMS

problem = CityMapProblem(num_cities=60, seed=42)


def test_random_paths_are_valid():
    for seed in range(200):
        path = random_path(problem, random.Random(seed))
        assert path[0] == problem.start and path[-1] == problem.goal
        assert len(set(path)) == len(path), "repeated city"
        assert is_valid_path(problem, path)


def test_is_valid_path_rejects_bad_paths():
    good = random_path(problem, random.Random(0))
    assert not is_valid_path(problem, good[1:])                  # wrong start
    assert not is_valid_path(problem, good[:-1])                 # wrong end
    assert not is_valid_path(problem, good[:2] + good[1:])       # repeated city
    assert not is_valid_path(problem, [problem.start, problem.goal]) \
        or problem.goal in problem.graph[problem.start]          # missing road


def test_fitness_prefers_shorter_paths():
    a, b = (random_path(problem, random.Random(s)) for s in (1, 2))
    if problem.path_cost(a) < problem.path_cost(b):
        assert fitness(problem, a) > fitness(problem, b)
    else:
        assert fitness(problem, a) <= fitness(problem, b)


def test_crossover_always_valid():
    rng = random.Random(0)
    used_shared_city = 0
    for _ in range(2000):
        a = random_path(problem, rng)
        b = random_path(problem, rng)
        child = crossover(problem, a, b, rng)
        assert is_valid_path(problem, child), (a, b, child)
        if child != a:
            used_shared_city += 1
    assert used_shared_city > 0, "crossover never actually mixed two parents"


def test_crossover_fallback_without_shared_city():
    # Hand-made "diamond" map:  S - A - G  and  S - B - G  (no shared middle city)
    diamond = CityMapProblem(num_cities=6, seed=1)
    diamond.graph = {"S": {"A": 1, "B": 2}, "A": {"S": 1, "G": 1},
                     "B": {"S": 2, "G": 2}, "G": {"A": 1, "B": 2}}
    diamond.start, diamond.goal = "S", "G"
    child = crossover(diamond, ["S", "A", "G"], ["S", "B", "G"], random.Random(0))
    assert child == ["S", "A", "G"]          # fallback = copy of parent A
    assert is_valid_path(diamond, child)


def test_mutation_keeps_paths_valid():
    rng = random.Random(1)
    path = random_path(problem, rng)
    for _ in range(5000):
        path = neighbour(problem, path, rng)
        assert is_valid_path(problem, path)


def test_ga_result_format_and_elitism():
    result = genetic(problem, seed=3, pop_size=30, generations=60, mutation_rate=0.3)
    for key in ("path", "cost", "time", "history", "seed"):     # team format
        assert key in result, key
    assert result["seed"] == 3
    assert len(result["history"]) == 60
    assert is_valid_path(problem, result["path"])
    assert abs(problem.path_cost(result["path"]) - result["cost"]) < 1e-9
    # Elitism: the best cost may never get worse from one generation to the next.
    h = result["history"]
    assert all(h[i + 1] <= h[i] for i in range(len(h) - 1)), "elitism lost the best"
    assert result["cost"] == h[-1]


def test_ga_is_reproducible():
    r1 = genetic(problem, seed=7, pop_size=20, generations=30)
    r2 = genetic(problem, seed=7, pop_size=20, generations=30)
    assert r1["path"] == r2["path"] and r1["history"] == r2["history"]


def test_ga_tiny_population():
    r = genetic(problem, seed=0, pop_size=1, generations=5)
    assert is_valid_path(problem, r["path"])


def test_runner_csv_png_and_failure_handling():
    def broken(problem, seed=0):
        raise RuntimeError("deliberate crash")

    algos = {name: (f, {**p}) for name, (f, p) in ALGORITHMS.items()}
    algos["HC"][1].update(max_iters=500, restarts=2)              # keep test fast
    algos["SA"][1].update(max_iters=2000)
    algos["GA"][1].update(generations=30)
    algos["BROKEN"] = (broken, {})

    with tempfile.TemporaryDirectory() as out:
        summary = run_experiments(problem, seeds=[0, 1, 2], algorithms=algos, out_dir=out)
        for name in ("local_search_runs.csv", "local_search_summary.csv",
                     "local_search_histories.json", "local_search_convergence.png"):
            assert os.path.getsize(os.path.join(out, name)) > 0, name

        by_name = {r["algorithm"]: r for r in summary}
        for name in ("HC", "SA", "GA"):
            assert by_name[name]["runs_ok"] == 3 and by_name[name]["runs_failed"] == 0
            assert by_name[name]["best_cost"] <= by_name[name]["average_cost"] <= by_name[name]["worst_cost"]
        # The crash is reported, not counted as a success, and gets no fake cost.
        assert by_name["BROKEN"]["runs_ok"] == 0 and by_name["BROKEN"]["runs_failed"] == 3
        with open(os.path.join(out, "local_search_runs.csv")) as f:
            broken_rows = [r for r in csv.DictReader(f) if r["algorithm"] == "BROKEN"]
        assert all(r["status"].startswith("failed") and r["cost"] == "" for r in broken_rows)


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"\nAll {len(tests)} tests passed.")
