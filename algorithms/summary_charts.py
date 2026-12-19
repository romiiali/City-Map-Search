"""Simple plots using the measured comparison results."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Patch


def plot_summary(rows, optimum, filename):
    names = [r["algorithm"] for r in rows]
    fig, axes = plt.subplots(2, 2, figsize=(13, 8))
    for ax, key, title in zip(axes.flat, ["cost", "time_s", "peak_kib", "expanded"],
                              ["Path cost (local: mean)", "Time (seconds)",
                               "Peak Python memory (KiB)", "Nodes expanded (graph search)"]):
        valid = [r for r in rows if r[key] != ""]
        ax.bar([r["algorithm"] for r in valid], [r[key] for r in valid], color="#3777ad")
        ax.set_title(title)
        ax.tick_params(axis="x", rotation=35, labelsize=8)
        ax.grid(axis="y", alpha=0.25)
        if key == "cost":
            ax.axhline(optimum, color="red", linestyle="--", label="UCS optimum")
            ax.legend()
        if key in ("time_s", "expanded"):
            ax.set_yscale("log")
    fig.tight_layout()
    fig.savefig(filename, dpi=150)
    plt.close(fig)


def plot_search_maps(problem, results, names, filename):
    roads = [(problem.coords[a], problem.coords[b])
             for a in problem.graph for b in problem.graph[a] if a < b]
    fig, axes = plt.subplots(2, 2, figsize=(12, 11))
    for ax, name in zip(axes.flat, names):
        result = results[name]
        ax.add_collection(LineCollection(roads, colors="lightgray", linewidths=0.45))
        for cities, color, size in [(problem.graph, "gray", 3),
                                    (set(result["explored"]), "#45a5dd", 8)]:
            points = [problem.coords[c] for c in cities]
            if points:
                x, y = zip(*points)
                ax.scatter(x, y, c=color, s=size)
        x, y = zip(*(problem.coords[c] for c in result["path"]))
        ax.plot(x, y, color="red", linewidth=1.7)
        for city, color in [(problem.start, "green"), (problem.goal, "orange")]:
            x, y = problem.coords[city]
            ax.scatter(x, y, c=color, s=65, zorder=5)
        ax.set_title(f"{name}: cost {result['cost']:.1f}, expanded {result['nodes_expanded']}")
        ax.set_aspect("equal")
        ax.axis("off")
    fig.legend(handles=[Patch(color=c, label=l) for c, l in
                       [("gray", "Map"), ("#45a5dd", "Explored"), ("red", "Route"),
                        ("green", "Start"), ("orange", "Goal")]], loc="lower center", ncol=5)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(filename, dpi=150)
    plt.close(fig)
