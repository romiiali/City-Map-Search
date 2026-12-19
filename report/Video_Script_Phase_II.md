# Three-minute Phase II video (four speakers)

**0:00–0:30 — Shehab (introduction).** Show the map and main.py.
Our project finds the cheapest route between cities. We kept the connected
2,000-city map with seed 42 and corrected road weights by rounding upward.
We compared four uninformed methods, two informed methods using two
heuristics, and three local search methods. Every reported route was checked
against the map.

**0:30–1:10 — Member 1 (informed search).** Show informed_maps.png.
Our first heuristic estimates the distance using a straight line. The second
estimates the minimum number of roads and multiplies that by the cheapest
road cost. Both are lower bounds. Greedy looks only at the heuristic,
while A* also includes the distance already travelled. Both A* versions
found the UCS optimum of 223.6. A* with h1 expanded 1,407 nodes; with h2
it expanded 1,968.

**1:10–1:50 — Member 2 (HC and SA).** Show convergence panels.
Our local solution is a valid path with no repeated cities. We start with
a randomized DFS path, and change a short segment to find a new route.
Hill Climbing accepts only improvements and restarts when stuck. Simulated
Annealing can accept worse routes early, but cools down over time. Across
ten seeds, Hill Climbing averaged 269.3, and SA averaged 333.7.

**1:50–2:30 — Member 3 (GA).** Show GA panel and local results.
The Genetic Algorithm keeps a population of 100 paths. Tournament selection
chooses parents, crossover joins them at a shared city, and mutation reroutes
a segment. The two best paths survive. Over 200 generations and ten seeds,
GA averaged 226.7 and found the optimum twice. It is the strongest local
method here, but needs more time than graph search.

**2:30–3:00 — Shehab (comparison).** Show summary.png, comparison.csv and bonus output.
UCS and A* found the cheapest route; DFS was quick but costly, and IDS
repeated many expansions. A* with h1 is our recommendation because it keeps
the best cost and reduces expansions. Our optional traffic game uses minimax
to test the worst single-road delay and the driver's best response, raising
the cheapest cost from 223.6 to 228.2. Thank you.

Rehearse and adjust pace. These are suggested speaking parts, not a recording.
