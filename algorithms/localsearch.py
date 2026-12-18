"""
localsearch.py - TEMPORARY ADAPTER (added by Member 3, contains NO logic).

Why this file exists
--------------------
Member 2's shared local-search code (random_path, neighbour, remove_loops,
make_result, avg_move_delta) is saved as  'localsearch-HillClimbing.py'.
Python cannot `import` a file whose name contains a '-', so
hillclimbing.py / simulatedAnnealing.py / genetic.py, which all do
`from algorithms.localsearch import ...`, would crash.

This adapter simply LOADS Member 2's file and re-exports its functions,
so there is still only ONE implementation (Member 2's).

How to remove it (once Member 2 fixes the file name)
----------------------------------------------------
    git rm algorithms/localsearch.py
    git mv algorithms/localsearch-HillClimbing.py algorithms/localsearch.py
Nothing else needs to change: every import already says `algorithms.localsearch`.
"""
import importlib.util
import os

_FILE = os.path.join(os.path.dirname(__file__), "localsearch-HillClimbing.py")
_spec = importlib.util.spec_from_file_location("algorithms._member2_localsearch", _FILE)
_member2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_member2)

# Re-export Member 2's functions under the names everyone imports.
random_path = _member2.random_path
neighbour = _member2.neighbour
remove_loops = _member2.remove_loops
make_result = _member2.make_result
avg_move_delta = _member2.avg_move_delta
