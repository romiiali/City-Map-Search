"""
genetic.py - Genetic Algorithm for City Map Routing (Member 3).

Uses the SAME solution representation as Hill Climbing and Simulated
Annealing (see localsearch.py):

    Individual : a complete simple path [start, ..., goal]
                 (no repeated city, every consecutive pair is a real road)
    Fitness    : 1 / path_cost   -> shorter path = higher fitness
    Selection  : tournament of size 3 (fittest of 3 random individuals wins)
    Elitism    : the best ELITE_SIZE paths are copied unchanged to the next
                 generation, so the best solution is never lost
    Crossover  : cut both parents at a city they share:
                     child = A[start ... c)  +  B[c ... goal]
    Mutation   : Member 2's "segment re-route" move  neighbour(problem, path, rng)

Member 2's random_path, neighbour, remove_loops and make_result are reused;
nothing is re-implemented here.
"""
import math
import random
import time

from algorithms.localsearch import random_path, neighbour, remove_loops, make_result

TOURNAMENT_SIZE = 3   # how many individuals compete in one tournament
ELITE_SIZE = 2        # how many of the best paths survive unchanged


def is_valid_path(problem, path):
    """True if `path` starts at start, ends at goal, never repeats a city,
    and every step uses a real road."""
    if not path or path[0] != problem.start or path[-1] != problem.goal:
        return False
    if len(set(path)) != len(path):            # a repeated city
        return False
    return all(b in problem.graph[a] for a, b in zip(path, path[1:]))


def fitness(problem, path):
    """fitness = 1 / cost  (shorter path -> bigger fitness)."""
    cost = problem.path_cost(path)
    if cost == 0:              # only when start == goal: perfect solution,
        return math.inf        # and we must not divide by zero
    return 1.0 / cost


def tournament(population, fitnesses, rng):
    """Pick TOURNAMENT_SIZE random individuals, return the fittest one."""
    contenders = [rng.randrange(len(population)) for _ in range(TOURNAMENT_SIZE)]
    winner = max(contenders, key=lambda i: fitnesses[i])
    return population[winner]


def crossover(problem, parent_a, parent_b, rng):
    """Join A's beginning to B's ending at a shared city.

    Example:  A = [S, x, c, y, G]   B = [S, p, q, c, r, G]   shared city c
              child = [S, x] + [c, r, G] = [S, x, c, r, G]

    The child is connected because A[i-1] -> c is a road of A, and B is
    connected from c onwards. remove_loops() then deletes any cycle the
    join may create (a city that appears in both halves).
    """
    cities_in_b = set(parent_b)
    # Shared cities, excluding start and goal (cutting there just copies a parent).
    shared = [c for c in parent_a[1:-1] if c in cities_in_b]
    if not shared:
        return list(parent_a)          # fallback: no shared city -> copy parent A

    cut = rng.choice(shared)
    child = parent_a[:parent_a.index(cut)] + parent_b[parent_b.index(cut):]
    child = remove_loops(child)        # Member 2's helper: removes repeated cities

    if not is_valid_path(problem, child):   # safety net: never return a bad route
        return list(parent_a)
    return child


def genetic(problem, seed=0, pop_size=100, generations=200, mutation_rate=0.5):
    """Run the GA and return the team's shared result dict (see make_result):
    path, cost, time, history (best cost after each generation), seed, ...
    """
    if pop_size < 1 or generations < 0:
        raise ValueError("pop_size must be >= 1 and generations >= 0")

    rng = random.Random(seed)          # fixed seed -> reproducible run
    t0 = time.perf_counter()

    # 1) Initial population: random valid paths from Member 2's random_path.
    population = [random_path(problem, rng) for _ in range(pop_size)]
    best = min(population, key=problem.path_cost)
    history = []

    for _ in range(generations):
        fitnesses = [fitness(problem, p) for p in population]

        # 2) Elitism: copy the ELITE_SIZE fittest paths straight across.
        ranked = sorted(range(len(population)), key=lambda i: fitnesses[i],
                        reverse=True)
        new_population = [population[i] for i in ranked[:ELITE_SIZE]]

        # 3) Fill the rest with children: select -> crossover -> mutate.
        while len(new_population) < pop_size:
            parent_a = tournament(population, fitnesses, rng)
            parent_b = tournament(population, fitnesses, rng)
            child = crossover(problem, parent_a, parent_b, rng)
            # Mutation with probability mutation_rate (needs >= 2 cities).
            if rng.random() < mutation_rate and len(child) > 1:
                child = neighbour(problem, child, rng)
            new_population.append(child)

        population = new_population

        # 4) Record the best cost of this generation. Because of elitism the
        #    previous best is still in the population, so this never gets worse.
        best = min(population, key=problem.path_cost)
        history.append(problem.path_cost(best))

    return make_result(problem, best, history, time.perf_counter() - t0, seed,
                       iterations=len(history), pop_size=pop_size,
                       generations=generations, mutation_rate=mutation_rate)
