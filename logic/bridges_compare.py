# logic/bridges_compare.py

def normalize_edge(edge):
    """Convert edge dict to frozenset for unordered comparison."""
    return frozenset([edge['source'], edge['target']])

def diff_bridges(user_edges, solution_edges):
    """
    Compare user's selected edges with solution edges.
    
    user_edges: list of dicts [{source, target}, ...]
    solution_edges: list of dicts [{source, target}, ...]
    
    Returns:
        dict: {
            "missing_bridges": (bool, [count, list_of_missing_edges]),
            "extra_edges": (bool, [count, list_of_extra_edges])
        }
    """
    user_set = set(normalize_edge(e) for e in user_edges)
    solution_set = set(normalize_edge(e) for e in solution_edges)

    missing = solution_set - user_set
    extra = user_set - solution_set

    return {
        "missing_bridges": (len(missing) == 0, [len(missing), [list(e) for e in missing]]),
        "extra_edges": (len(extra) == 0, [len(extra), [list(e) for e in extra]])
    }
