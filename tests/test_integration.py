"""Small deterministic tests for comparison and the minimax game."""
import math
from problem import CityMapProblem
from algorithms.ucs import ucs
from algorithms.minimax import minimax
from experiments.compare_all import SEARCHES, check_result


def main():
    problem = CityMapProblem(num_cities=60, seed=42)
    for name, run in SEARCHES.items():
        result = run(problem)
        check_result(problem, result)
        if name.startswith("A*"):
            assert math.isclose(result["cost"], ucs(problem)["cost"], abs_tol=1e-6)
    print("PASS: all graph searches return valid routes")

    # On a diamond, the attacker doubles one road; MIN can take another route.
    problem.graph = {"S": {"A": 1, "B": 1.2}, "A": {"S": 1, "G": 1},
                     "B": {"S": 1.2, "G": 1.2}, "G": {"A": 1, "B": 1.2}}
    problem.start, problem.goal = "S", "G"
    before = {a: dict(b) for a, b in problem.graph.items()}
    result = minimax(problem)
    assert math.isclose(result["normal_cost"], 2)
    assert math.isclose(result["worst_cost"], 2.4)
    assert result["path"] == ["S", "B", "G"]
    assert problem.graph == before
    print("PASS: minimax chooses worst traffic and restores map")


if __name__ == "__main__":
    main()
