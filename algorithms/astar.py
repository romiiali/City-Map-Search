"""astar.py - A* Search for the City Map Routing problem.

Idea: expand the frontier node with the lowest f(n) = g(n) + h(n):
    g(n) = road distance already travelled (exact)
    h(n) = estimated distance still to go (heuristic)
So f(n) estimates the cost of the cheapest full route through n.

This is the UCS code with one change: the priority is g + h instead of g.
With h = 0 it IS UCS.

Optimal when h is ADMISSIBLE (never overestimates). Both problem.h1 and
problem.h2 are admissible and consistent, so A* returns the same cost as UCS
while expanding fewer nodes. The better (larger, still admissible) the
heuristic, the fewer nodes A* expands: h1 >= h2 everywhere, so A* with h1
expands fewer nodes than A* with h2.

Complete: yes (step costs > 0, finite map).
Optimal : yes, with an admissible h.
Time / space: exponential in the worst case; in practice far fewer
expansions than UCS with a good heuristic.
"""
import heapq
import itertools
import time

from node import Node


def astar(problem, h):
    """h is a heuristic function: h(state) -> estimated cost to the goal,
    for example problem.h1 or problem.h2."""
    start_time = time.perf_counter()

    start = Node(problem.initial_state())

    # Heap entries are (f, tie_breaker, node), with f = g + h.
    counter = itertools.count()
    frontier = [(start.path_cost + h(start.state), next(counter), start)]

    # best_g[city] = cheapest g found so far for that city.
    best_g = {start.state: 0.0}

    nodes_generated = 1
    nodes_expanded = 0
    max_frontier = 1

    explored = []             # expansion order (for visualisation)
    search_edges = []         # (parent, child) edges of the search tree

    while frontier:
        _, _, current = heapq.heappop(frontier)
        g = current.path_cost

        # Stale entry: a cheaper path to this city was found after this
        # entry was pushed, so skip it (lazy deletion, as in UCS).
        if g > best_g[current.state]:
            continue

        # Goal test on EXPANSION -> optimal path (as in UCS).
        if problem.is_goal(current.state):
            return _result(current, nodes_generated, nodes_expanded,
                           max_frontier, start_time, explored, search_edges)

        explored.append(current.state)
        nodes_expanded += 1

        for action, next_state, cost in problem.successors(current.state):
            new_g = g + cost
            # Add the child only if this is the cheapest path seen to it.
            # (With a consistent h an expanded city never gets a cheaper
            #  path, so this also acts as the "closed set" check.)
            if new_g < best_g.get(next_state, float("inf")):
                best_g[next_state] = new_g
                child = Node(next_state, current, action, new_g)
                f = new_g + h(next_state)
                heapq.heappush(frontier, (f, next(counter), child))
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
