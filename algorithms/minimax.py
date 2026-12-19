"""Bonus: a two-player traffic game on the same city map."""
from algorithms.ucs import ucs


def minimax(problem, traffic_factor=2):
    """MAX slows one road; MIN chooses the cheapest route after the change.

    MIN's value is the minimum cost among all legal routes (found by UCS).
    MAX selects the road giving the largest of these minimum costs.
    Only roads on one original shortest route need testing: slowing any
    other road leaves that route unchanged, so cannot increase its cost.
    """
    if traffic_factor < 1:
        raise ValueError("Traffic factor must be at least 1")

    normal = ucs(problem)
    worst_cost = normal["cost"]
    worst_path = normal["path"]
    worst_road = None
    scenarios = []

    for a, b in zip(normal["path"], normal["path"][1:]):
        original = problem.graph[a][b]
        # Traffic affects both directions. Always restore the original map.
        problem.graph[a][b] = problem.graph[b][a] = original * traffic_factor
        try:
            reply = ucs(problem)
            scenarios.append({"road": [a, b], "cost": reply["cost"]})
            if reply["cost"] > worst_cost + 1e-9:
                worst_cost = reply["cost"]
                worst_path = reply["path"]
                worst_road = (a, b)
        finally:
            problem.graph[a][b] = problem.graph[b][a] = original

    return {"normal_cost": normal["cost"], "normal_path": normal["path"],
            "worst_cost": worst_cost, "path": worst_path, "road": worst_road,
            "traffic_factor": traffic_factor, "scenarios": scenarios}
