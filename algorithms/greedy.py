"""greedy.py - Greedy Best-First Search for the City Map Routing problem.

Idea: always expand the frontier node that LOOKS closest to the goal,
using only the heuristic h(n). The cost so far g(n) is ignored.

    priority = h(n)          (UCS uses g(n), A* uses g(n) + h(n))

Because it ignores g(n), Greedy can follow a road that heads toward the goal
but turns out to be long, so it is NOT optimal. It usually expands very few
nodes, so it is fast.

Complete: yes on this finite map (graph search: each city is added once).
Optimal : no.
Time / space: O(b^m) worst case, m = max depth; much less with a good h.
"""
import heapq
import itertools
import time

from node import Node


def greedy(problem, h):
    """h is a heuristic function: h(state) -> estimated cost to the goal,
    for example problem.h1 or problem.h2."""
    start_time = time.perf_counter()

    start = Node(problem.initial_state())

    # Heap entries are (h, tie_breaker, node). The counter keeps equal-h
    # nodes in insertion order and stops heapq from comparing Nodes.
    counter = itertools.count()
    frontier = [(h(start.state), next(counter), start)]

    # Every city that was ever added to the frontier. Greedy does not care
    # about cheaper paths, so a city is added only the first time it is seen.
    reached = {start.state}

    nodes_generated = 1
    nodes_expanded = 0
    max_frontier = 1

    explored = []             # expansion order (for visualisation)
    search_edges = []         # (parent, child) edges of the search tree

    while frontier:
        _, _, current = heapq.heappop(frontier)

        # Goal test on expansion (same structure as UCS / A*).
        if problem.is_goal(current.state):
            return _result(current, nodes_generated, nodes_expanded,
                           max_frontier, start_time, explored, search_edges)

        explored.append(current.state)
        nodes_expanded += 1

        for action, next_state, cost in problem.successors(current.state):
            if next_state in reached:
                continue
            reached.add(next_state)
            child = Node(next_state, current, action,
                         current.path_cost + cost)
            heapq.heappush(frontier, (h(next_state), next(counter), child))
            search_edges.append((current.state, next_state))
            nodes_generated += 1

        max_frontier = max(max_frontier, len(frontier))

    # Frontier empty and goal never reached -> no solution.
    return {
        "path": [],
        "cost": float("inf"),
        "nodes_generated": nodes_generated,
        "nodes_expanded": nodes_expanded,
        "max_frontier": max_frontier,
        "time": time.perf_counter() - start_time,
        "explored": explored,
        "search_edges": search_edges,
    }


def _result(goal_node, generated, expanded, max_frontier, start_time,
            explored, search_edges):
    """Same output format as ucs.py so main.py can compare them."""
    return {
        "path": goal_node.path(),
        "cost": goal_node.path_cost,
        "nodes_generated": generated,
        "nodes_expanded": expanded,
        "max_frontier": max_frontier,
        "time": time.perf_counter() - start_time,
        "explored": explored,
        "search_edges": search_edges,
    }
