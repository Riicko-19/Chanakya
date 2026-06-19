"""
problems/__init__.py — Problem registry for the Chanakya system.

The PROBLEM_REGISTRY maps a problem ID string to the module that contains
its `get_problem()` factory. Adding a new problem to Chanakya requires only:
  1. Dropping a new module into this package.
  2. Adding one entry to PROBLEM_REGISTRY.

The Mentor engine imports from here rather than from individual modules,
so the rest of the codebase stays completely decoupled from problem details.
"""

from typing import Dict, Callable
from chanakya.models import Problem

# Lazy imports: modules are only loaded when actually requested.
# This keeps startup time fast even as the problem library grows.
PROBLEM_REGISTRY: Dict[str, str] = {
    "largest_element": "chanakya.problems.largest_element",
}


def load_problem(problem_id: str) -> Problem:
    """
    Dynamically import and return the Problem for the given ID.

    Args:
        problem_id: The slug identifying the problem (e.g. "largest_element").

    Returns:
        A Problem instance built by the corresponding module's get_problem().

    Raises:
        ValueError: If problem_id is not found in the registry.
        ImportError: If the registered module cannot be imported.
    """
    if problem_id not in PROBLEM_REGISTRY:
        available = ", ".join(PROBLEM_REGISTRY.keys())
        raise ValueError(
            f"Unknown problem ID: '{problem_id}'. "
            f"Available problems: {available}"
        )

    import importlib
    module_path = PROBLEM_REGISTRY[problem_id]
    module = importlib.import_module(module_path)
    return module.get_problem()
