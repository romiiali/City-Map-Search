# City Map Search — CSAI 301 Phase II

This project finds routes on a connected, undirected map with 2,000 cities
and positive road costs. The map uses seed 42 and the farthest pair of cities.
The default start and goal are City127 and City592.

## Setup and run (Windows PowerShell)

Open the project root in VS Code. Python 3.12 was used for the integrated
benchmark; Python 3.13/3.14 can also be used if the dependencies install.

```powershell
python -m pip install -r requirements.txt
python main.py
python bonus.py
```

The main run builds the map, runs four Phase I algorithms, four informed
configurations (two algorithms, two heuristics each), and three local search
algorithms with seeds 0–9. It also measures peak Python memory in separate
runs, using seed 0 for the local methods. Allow a few minutes.
Plots are saved as PNG files rather than opening windows.

## Outputs

Open `experiments/results/`:

- comparison.csv: all nine algorithms (11 rows including both heuristics),
  cost, time, peak KiB, generated/expanded nodes, frontier/population,
  optimum matches, completeness.
- paths.json: graph-search routes and best local-search route across seeds.
- local_search_runs.csv and local_search_summary.csv: 30 runs and summaries.
- local_search_histories.json, local_search_convergence.png: convergence.
- phase1_maps.png, informed_maps.png: explored cities and final routes.
- summary.png: cost, time, memory and expanded nodes.
- minimax.json: traffic scenarios and the best response in the worst case.
- ga_parameter_sweep.csv: teammate's existing GA tuning experiment.
- hc_sa_tuning.csv: quick three-seed HC/SA parameter check.

Run again with `python -m experiments.compare_all` or use the teammate's
separate runner `python experiments/local_search_runs.py` (it writes its own
versions of the local search CSVs/history and plot).
Optional tuning: `python -m experiments.quick_tuning`.

## Algorithm format and measurement

All results contain path, cost and time. Graph searches also return
nodes_generated, nodes_expanded, max_frontier, explored and search_edges.
Local search returns history, seed and iterations; GA also returns pop_size.
The comparison uses blank cells for tree metrics that do not apply to local
search. Local cost and time are means across 10 seeds. Peak KiB is Python
allocation memory (not total process RAM), measured separately for each
algorithm, seed 0 for random methods, excluding map construction and plots.
Graph expansion counters preserve the original implementations: DFS/IDS
include the tested goal, while BFS/UCS/Greedy/A* do not.
Completeness for local methods means finding a feasible path on this
connected map because their initialization is randomized DFS; it does not
mean guaranteed cheapest cost or support for disconnected maps.

## Verification

```powershell
python -m tests.test_integration
python tests/test_genetic.py
```

The benchmark checks route endpoints, valid edges, no repeated cities,
reported cost, and equality of A* and UCS costs. Timing can vary by machine.
The minimax bonus is a separate two-player extension: an adversary doubles
one road's cost, then the driver minimizes the route cost with that traffic.
It does not alter the original map or the main benchmark.

## Changes since Phase I

The team already changed road lengths from rounding to nearest tenth to
rounding upward, preventing zero-length edges and keeping both heuristics
consistent. The original Phase I 2,000-city benchmark is rerun in main.py.
The integration leaves the core algorithms and CityMapProblem intact.
The existing HC/SA tuning script had incorrect import filenames; corrected.

## Report and video

The report draft, its editable Python source, contribution statement and
three-minute script are in report/. To rebuild the PDF, install reportlab
and run `python report/build_report.py` from the root. Fill the three missing
member names/IDs, confirm the contribution statement and record the video
before submission. The PDF uses the saved run results; if you rerun the
benchmark for submission, update the report's discussion and figures as needed.
