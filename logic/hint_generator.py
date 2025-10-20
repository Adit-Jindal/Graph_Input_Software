def generate_hints(user_g, target_g):
    hints = []
    user_nodes = set(user_g.nodes())
    target_nodes = set(target_g.nodes())
    if user_nodes != target_nodes:
        missing = target_nodes - user_nodes
        extra = user_nodes - target_nodes
        if missing:
            hints.append(f"Missing nodes: {sorted(list(missing))}")
        if extra:
            hints.append(f"Extra nodes: {sorted(list(extra))}")
    user_edges = set(user_g.edges())
    target_edges = set(target_g.edges())
    if user_edges != target_edges:
        missing = target_edges - user_edges
        extra = user_edges - target_edges
        if missing:
            hints.append(f"Missing edges: {sorted(list(missing))}")
        if extra:
            hints.append(f"Extra edges: {sorted(list(extra))}")
    if not hints:
        hints.append('Graphs differ but no simple hint could be generated')
    return hints
