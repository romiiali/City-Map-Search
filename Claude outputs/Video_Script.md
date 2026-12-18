# Video Script: Uninformed Search on a 2,000-City Map

Target length: 3:00. Four speakers, about 400 words. Each part should take 40 to 45 seconds.

All numbers below come from the results table on the 2,000-city map.

| Algorithm | Cost | Hops | Generated | Expanded | Max frontier | Time (s) |
|---|---|---|---|---|---|---|
| BFS | 226.3 | 92 | 1,962 | 1,947 | 55 | 0.0044 |
| DFS | 486.4 | 220 | 1,884 | 1,714 | 282 | 0.0045 |
| UCS | 218.4 | 98 | 2,207 | 1,972 | 59 | 0.0066 |
| IDS | 226.3 | 92 | 705,990 | 705,943 | 82 | 2.4113 |

---

## Member 1: BFS (introduction and problem) (0:00 - 0:45)
*On screen: title, then the results table with the BFS row highlighted.*

Hi everyone! Our project finds a route between two cities on a road map and compares four uninformed search algorithms.

A state is the city you are in, an action is driving to a neighbouring city, and the road length is the cost. To make it a real test, we used a map of 2,000 cities.

I did Breadth-First Search. It uses a queue and expands the shallowest city first, level by level.

BFS found a path of 92 roads, the fewest possible, at a cost of 226.3. It expanded 1,947 cities, almost the whole map, but its queue never passed 55. The catch: it counts roads, not distance, so it is not always the cheapest.

---

## Member 2: DFS (0:45 - 1:30)
*On screen: the DFS row highlighted.*

I did Depth-First Search. It uses a stack and dives down one branch as far as it can before backing up.

On this map that was costly. DFS found a path of 220 roads, more than twice as long as BFS, with a cost of 486.4, which is over twice the best route.

It also needed the biggest frontier, 282 cities, about five times BFS's, because it keeps piling up unexplored branches as it goes deeper.

So DFS is simple and fast, 0.0045 seconds, but it gives no guarantee about the quality of the answer.

---

## Member 3: UCS (1:30 - 2:15)
*On screen: the UCS row highlighted.*

I did Uniform-Cost Search. It works like BFS, but it always expands the cheapest path so far, using a priority queue.

That makes it the only algorithm here that is guaranteed to find the cheapest route. UCS found a cost of 218.4, about four percent better than BFS. Its path actually has more roads, 98 instead of 92, but they are shorter ones.

The price is some extra work: it expanded 1,972 cities and took 0.0066 seconds, about one and a half times BFS's time.

If the cost of the trip matters, choose UCS.

---

## Member 4: IDS and conclusion (2:15 - 3:00)
*On screen: the IDS row highlighted, then the whole table.*

I did Iterative Deepening Search. It repeats depth-limited DFS with a limit of zero, one, two and so on, so it is complete like BFS, and its frontier stayed small, at 82 cities.

It found the same 92-road path as BFS, with the same cost of 226.3. But it had to repeat so much work that it expanded over 705,000 cities, about 360 times more than BFS, and took 2.4 seconds, over 500 times longer.

To sum up: UCS when cost matters, BFS when you count steps, DFS when any answer will do, and IDS when memory is the limit. Thanks for watching!
