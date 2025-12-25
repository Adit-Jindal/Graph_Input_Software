import networkx as nx

# ---------- Helpers ----------

def cytoscape_to_nx_graph(cy_json, directed=False):
    if directed:
        G = nx.DiGraph()
    else:
        G = nx.Graph()

    elements = cy_json.get("elements", {}) if isinstance(cy_json, dict) else {}
    nodes = elements.get("nodes", [])
    edges = elements.get("edges", [])

    for n in nodes:
        nid = str(n.get("data", {}).get("id"))
        if nid is not None:
            G.add_node(nid)

    for e in edges:
        d = e.get("data", {})
        src = d.get("source")
        tgt = d.get("target")
        if src is not None and tgt is not None:
            G.add_edge(str(src), str(tgt))

    return G

def normalize_edge(edge):
    """Convert edge dict to a canonical unordered representation.
    Handles both {source, target} and {data: {source, target}} formats.
    """
    if "data" in edge:
        src = str(edge["data"]["source"])
        tgt = str(edge["data"]["target"])
    else:
        src = str(edge["source"])
        tgt = str(edge["target"])
    return frozenset([src, tgt])


# ---------- Individual Checks ----------

def check_correct_edge_count(user_edges, num_nodes):
    expected = num_nodes - 1
    actual = len(user_edges)
    return expected == actual, [expected]


def check_edges_exist(user_edges, graph_edges):
    """Check if all user edges exist in the graph.
    user_edges: list of {source, target} dicts
    graph_edges: list of (source, target, data_dict) tuples from G.edges(data=True)
    """
    user_set = set(normalize_edge(e) for e in user_edges)
    graph_set = set(frozenset([str(u), str(v)]) for u, v, _ in graph_edges)
    invalid = user_set - graph_set
    return (len(invalid) == 0, [len(invalid), [list(e) for e in invalid]])


def check_connected(user_edges, nodes):
    """Check if user edges form a connected graph.
    user_edges: list of {source, target} dicts
    """
    G = nx.Graph()
    G.add_nodes_from(nodes)
    for e in user_edges:
        G.add_edge(str(e["source"]), str(e["target"]))
    return (nx.is_connected(G), [])


def check_acyclic(user_edges, nodes):
    """Check if user edges form an acyclic (tree) graph.
    user_edges: list of {source, target} dicts
    """
    G = nx.Graph()
    G.add_nodes_from(nodes)
    for e in user_edges:
        G.add_edge(str(e["source"]), str(e["target"]))
    return (nx.is_tree(G), [])


def check_minimum_weight(user_edges, G):
    """Check if user edges sum to minimum spanning tree weight.
    user_edges: list of {source, target} dicts
    G: NetworkX graph with edge weights
    """
    T = nx.Graph()
    T.add_nodes_from(G.nodes())
    for e in user_edges:
        u, v = str(e["source"]), str(e["target"])
        T.add_edge(u, v)

    user_weight = sum(G[u][v].get("weight", 1) for u, v in T.edges())
    mst = nx.minimum_spanning_tree(G)
    mst_weight = sum(G[u][v].get("weight", 1) for u, v in mst.edges())

    return (user_weight == mst_weight, [user_weight, mst_weight])


# ---------- Main Diff ----------

def diff_mst(user_edges, solution_graph):
    """
    Check whether user_edges form a valid MST.
    
    Returns a dict of checks in order, each as (bool, params)
    """
    results = {}
    G = cytoscape_to_nx_graph(solution_graph, solution_graph.get("directed", False))
    graph_nodes = list(G.nodes())
    graph_edges = list(G.edges(data=True))

    # 1. Correct edge count
    v, p = check_correct_edge_count(user_edges, len(graph_nodes))
    results["correct_edge_count"] = (v, p)
    if not v:
        return results

    # 2. Edges exist in graph
    v, p = check_edges_exist(user_edges, graph_edges)
    results["edges_exist"] = (v, p)
    if not v:
        return results

    # 3. Connected
    v, p = check_connected(user_edges, graph_nodes)
    results["is_connected"] = (v, p)
    if not v:
        return results

    # 4. Acyclic
    v, p = check_acyclic(user_edges, graph_nodes)
    results["acyclic"] = (v, p)
    if not v:
        return results

    # 5. Minimum total weight
    v, p = check_minimum_weight(user_edges, G)
    results["minimum_weight"] = (v, p)

    return results
