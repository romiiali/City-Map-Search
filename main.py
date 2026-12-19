"""Run the Phase II comparison on the team's 2,000-city map."""
from problem import CityMapProblem
from experiments.compare_all import compare, print_table


def main():
    print("Building map...", flush=True)
    problem = CityMapProblem(num_cities=2000, seed=42)
    print("Start:", problem.start, "| Goal:", problem.goal)
    print("Reachable states:", problem.count_states())
    print_table(compare(problem))


if __name__ == "__main__":
    main()
