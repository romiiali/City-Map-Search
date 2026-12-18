"""
local_search_visualization.py - convergence plot for HC, SA and GA (Member 3).

For every algorithm we have one history per seed (best cost after each
iteration / generation). The plot shows, per algorithm:
    - the AVERAGE history over all seeds (solid line)
    - a MIN-MAX band: the best and worst run at every step (shaded)
    - the optimal cost (found by UCS) as a dashed reference line

HC, SA and GA run for very different numbers of steps (tens of thousands of
iterations vs. a few hundred generations), so each algorithm gets its own
panel with its own x-axis. The y-axis (cost) is shared, so the panels can
still be compared directly.

Run on its own (after experiments/local_search_runs.py has saved the
histories):
    python algorithms/local_search_visualization.py
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")                 # draw to a file, no window needed
import matplotlib.pyplot as plt

COLORS = {"HC": "#257de0", "SA": "#f47230", "GA": "#00b894"}
X_LABELS = {"HC": "Iteration", "SA": "Iteration", "GA": "Generation"}
NAMES = {"HC": "Hill Climbing", "SA": "Simulated Annealing", "GA": "Genetic Algorithm"}


def pad_histories(histories):
    """Make all histories the same length.

    A run that stopped early (e.g. HC restarts ran out, SA reached T_min)
    keeps its final best cost from then on - its best cost can no longer
    change - so we pad it with its LAST value.
    """
    longest = max(len(h) for h in histories)
    return [h + [h[-1]] * (longest - len(h)) for h in histories]


def mean_min_max(histories):
    """Per step: average, minimum and maximum best cost over all runs."""
    padded = pad_histories(histories)
    columns = list(zip(*padded))      # columns[k] = all runs' costs at step k
    mean = [sum(col) / len(col) for col in columns]
    low = [min(col) for col in columns]
    high = [max(col) for col in columns]
    return mean, low, high


def plot_convergence(histories_by_algo, save_as="convergence.png", optimum=None):
    """histories_by_algo: {"HC": [history_seed0, history_seed1, ...], ...}"""
    algos = [a for a in histories_by_algo if histories_by_algo[a]]   # skip empty
    fig, axes = plt.subplots(1, len(algos), figsize=(5 * len(algos), 4.5),
                             sharey=True, squeeze=False)

    for ax, algo in zip(axes[0], algos):
        runs = histories_by_algo[algo]
        mean, low, high = mean_min_max(runs)
        steps = range(1, len(mean) + 1)
        color = COLORS.get(algo, "#257de0")

        ax.fill_between(steps, low, high, color=color, alpha=0.2, linewidth=0,
                        label=f"min-max over {len(runs)} runs")
        ax.plot(steps, mean, color=color, linewidth=2, label="average best cost")
        if optimum is not None:
            ax.axhline(optimum, color="#555555", linestyle="--", linewidth=1,
                       label=f"optimum (UCS) = {optimum:.1f}")

        ax.set_title(NAMES.get(algo, algo), fontsize=12)
        ax.set_xlabel(X_LABELS.get(algo, "Step"))
        ax.grid(True, color="#e5e5e5", linewidth=0.8)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.legend(frameon=False, fontsize=9)

    axes[0][0].set_ylabel("Best path cost so far")
    fig.suptitle("Convergence of local search (average and min-max over seeds)",
                 fontsize=13)
    fig.tight_layout()
    fig.savefig(save_as, dpi=150)
    plt.close(fig)
    return save_as


if __name__ == "__main__":
    # Stand-alone use: re-draw the plot from the histories the runner saved.
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    results = os.path.join(root, "experiments", "results")
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        results, "local_search_histories.json")
    with open(path) as f:
        data = json.load(f)
    out = plot_convergence(data["histories"],
                           os.path.join(results, "local_search_convergence.png"),
                           data.get("optimum"))
    print("Saved", out)
