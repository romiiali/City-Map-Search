"""informed_visualization.py - plots for Greedy Best-First Search and A*.

visualize_informed : one map with the explored cities and the final path.
compare_informed   : several runs side by side on the same map (for example
                     UCS, Greedy-h1, Greedy-h2, A*-h1, A*-h2), so you can SEE
                     how much each heuristic shrinks the explored area.

Colours match the UCS plots (reuses ucs_visualization._node_colors).
On a big map (more than LABEL_LIMIT cities) city names and road lengths
are hidden and the dots get smaller, otherwise the plot is unreadable.
"""
import math

import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.patches import Patch

from algorithms.ucs_visualization import _node_colors

LABEL_LIMIT = 100   # show names / road lengths only on maps this small


def _build_graph(problem):
    graph = nx.Graph()
    for city in problem.graph:
        graph.add_node(city)
        for neighbor in problem.graph[city]:
            graph.add_edge(city, neighbor)
    return graph


def _draw_map(ax, problem, graph, result, title):
    """Draw one search result on the given matplotlib axis."""
    small = len(graph) <= LABEL_LIMIT
    positions = problem.coords
    path = result["path"]
    explored = set(result["explored"])
    path_edges = list(zip(path, path[1:]))

    nx.draw_networkx_edges(graph, positions, ax=ax,
                           edge_color="lightgray", width=1 if small else 0.4)
    if small:
        edge_labels = {(a, b): problem.graph[a][b] for a, b in graph.edges}
        nx.draw_networkx_edge_labels(graph, positions, ax=ax,
                                     edge_labels=edge_labels,
                                     font_size=5, font_color="gray")

    nx.draw_networkx_nodes(graph, positions, ax=ax,
                           node_size=450 if small else 6,
                           node_color=_node_colors(graph.nodes, problem,
                                                   path, explored))
    if small:
        nx.draw_networkx_labels(graph, positions, ax=ax, font_size=7)
    else:
        # Start and goal are tiny on a big map: draw them bigger on top.
        nx.draw_networkx_nodes(graph, positions, ax=ax,
                               nodelist=[problem.start, problem.goal],
                               node_color=["green", "orange"], node_size=120)

    nx.draw_networkx_edges(graph, positions, ax=ax, edgelist=path_edges,
                           edge_color="red", width=3 if small else 2)

    ax.set_title(f"{title}\nCost: {result['cost']:.1f} | "
                 f"Hops: {len(path) - 1} | "
                 f"Expanded: {result['nodes_expanded']}", fontsize=10)
    ax.axis("off")


def _legend():
    return [
        Patch(color="green", label="Start"),
        Patch(color="orange", label="Goal"),
        Patch(color="red", label="Final Path"),
        Patch(color="lightblue", label="Explored (expanded)"),
        Patch(color="lightgray", label="Not Explored"),
    ]


def visualize_informed(problem, result, name, save_as=None, show=True):
    """One algorithm on the map. name is the title, e.g. 'A* with h1'."""
    graph = _build_graph(problem)
    fig, ax = plt.subplots(figsize=(15, 10))
    _draw_map(ax, problem, graph, result,
              f"{name} - City Map Search  "
              f"(Start: {problem.start} | Goal: {problem.goal})")
    ax.legend(handles=_legend(), loc="upper right")
    fig.tight_layout()
    if save_as:
        fig.savefig(save_as, dpi=150)
    if show:
        plt.show()
    plt.close(fig)


def compare_informed(problem, results, save_as=None, show=True):
    """results = {"UCS": ucs_result, "Greedy h1": ..., "A* h1": ..., ...}.
    Draws every result on the same map in a grid, 3 per row."""
    graph = _build_graph(problem)
    n = len(results)
    cols = min(3, n)
    rows = math.ceil(n / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(7 * cols, 6 * rows),
                             squeeze=False)

    for ax, (name, result) in zip(axes.flat, results.items()):
        _draw_map(ax, problem, graph, result, name)
    for ax in list(axes.flat)[n:]:          # hide unused grid cells
        ax.axis("off")

    fig.legend(handles=_legend(), loc="lower center", ncol=5)
    fig.suptitle(f"Explored states: Greedy vs A*  "
                 f"(Start: {problem.start} | Goal: {problem.goal})",
                 fontsize=14)
    fig.tight_layout(rect=(0, 0.04, 1, 0.96))
    if save_as:
        fig.savefig(save_as, dpi=150)
    if show:
        plt.show()
    plt.close(fig)
