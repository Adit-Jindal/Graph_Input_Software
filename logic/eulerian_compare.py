import networkx as nx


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


# ---------- Checks ----------

def check_nodes_exist(G, candidate_list):
    missing = [v for v in candidate_list if v not in G.nodes()]
    if missing:
        return False, [missing]
    return True, []


def check_consecutive_edges(G, candidate_list, directed=False):
    missing = []
    for i in range(len(candidate_list) - 1):
        u = candidate_list[i]
        v = candidate_list[i + 1]
        if directed:
            ok = G.has_edge(u, v)
        else:
            ok = G.has_edge(u, v) or G.has_edge(v, u)
        if not ok:
            missing.append((u, v))
    if missing:
        return False, [missing]
    return True, []


def check_all_edges_used(G, candidate_list, directed=False):
    """
    Verify that every edge in the graph is used exactly once by the path.
    """
    used = []

    for i in range(len(candidate_list) - 1):
        u = candidate_list[i]
        v = candidate_list[i + 1]
        if directed:
            used.append((u, v))
        else:
            used.append(tuple(sorted((u, v))))

    graph_edges = []
    for u, v in G.edges():
        if directed:
            graph_edges.append((u, v))
        else:
            graph_edges.append(tuple(sorted((u, v))))

    unused = [e for e in graph_edges if e not in used]
    extra = [e for e in used if e not in graph_edges]

    if unused or extra:
        return False, [unused]

    return True, []


def check_eulerian_degree_condition(G, directed=False):
    """
    Eulerian path degree conditions:
    - Undirected: exactly 0 or 2 nodes with odd degree
    - Directed: in-degree/out-degree rules
    """
    if not directed:
        odd = [n for n in G.nodes() if G.degree(n) % 2 == 1]
        if len(odd) in (0, 2):
            return True, odd
        return False, odd
    else:
        bad = []
        start = end = 0
        for n in G.nodes():
            outd = G.out_degree(n)
            ind = G.in_degree(n)
            if outd - ind == 1:
                start += 1
            elif ind - outd == 1:
                end += 1
            elif ind != outd:
                bad.append(n)
        if bad or not ((start == 1 and end == 1) or (start == 0 and end == 0)):
            return False, [bad]
        return True, []


# ---------- Main diff ----------

def diff_eulerian(candidate, graph_json, directed=False):
    """
    candidate: list of node labels (walk order)
    graph_json: cytoscape json
    Returns dict of checks performed in order.
    """
    results = {}
    G = cytoscape_to_nx_graph(graph_json, directed=directed)

    # 1. nodes_exist
    v, p = check_nodes_exist(G, candidate)
    results["nodes_exist"] = (v, p)
    if not v:
        return results

    # 2. consecutive_edges_exist
    v, p = check_consecutive_edges(G, candidate, directed)
    results["consecutive_edges_exist"] = (v, p)
    if not v:
        return results

    # 3. degree_condition
    v, p = check_eulerian_degree_condition(G, directed)
    results["degree_condition"] = (v, p)
    if not v:
        return results

    # 4. all_edges_used
    v, p = check_all_edges_used(G, candidate, directed)
    results["all_edges_used"] = (v, p)

    return results
