def compare_graphs(user_graph, correct_graph):
    missing_edges = list(set(correct_graph.edges()) - set(user_graph.edges()))
    extra_edges = list(set(user_graph.edges()) - set(correct_graph.edges()))
    missing_nodes = list(set(correct_graph.nodes()) - set(user_graph.nodes()))
    extra_nodes = list(set(user_graph.nodes()) - set(correct_graph.nodes()))

    is_correct = not (missing_edges or extra_edges or missing_nodes or extra_nodes)

    return {
        "correct": is_correct,
        "missing_nodes": missing_nodes,
        "extra_nodes": extra_nodes,
        "missing_edges": missing_edges,
        "extra_edges": extra_edges
    }
