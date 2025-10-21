# logic/shortest_path_compare.py
import networkx as nx

def cytoscape_to_nx_graph(cy_json, directed=False):
    """
    Convert cytoscape-style JSON ({'elements':{'nodes': [...], 'edges': [...]}}) to networkx Graph/DiGraph.
    Nodes: node['data']['id'] used as node id.
    Edges: use 'source'/'target' from edge['data'].
    """
    if directed:
        G = nx.DiGraph()
    else:
        G = nx.Graph()

    elements = cy_json.get("elements", {}) if isinstance(cy_json, dict) else {}
    nodes = elements.get("nodes", []) if elements else []
    edges = elements.get("edges", []) if elements else []

    for n in nodes:
        nid = str(n.get("data", {}).get("id"))
        if nid is None:
            continue
        G.add_node(nid)

    for e in edges:
        d = e.get("data", {})
        src = d.get("source")
        tgt = d.get("target")
        if src is None or tgt is None:
            continue
        G.add_edge(str(src), str(tgt))

    return G


def check_nodes_exist(G, candidate_list):
    given = list(candidate_list)
    missing = [v for v in given if v not in G.nodes()]
    if missing:
        return False, missing
    return True, []


def check_no_repeats(candidate_list):
    seen = set()
    duplicates = []
    for v in candidate_list:
        if v in seen and v not in duplicates:
            duplicates.append(v)
        seen.add(v)
    if duplicates:
        return False, duplicates
    return True, []


def check_correct_length(G, candidate_list):
    n = G.number_of_nodes()
    L = len(candidate_list)
    if L != n:
        return False, [n, L]
    return True, [n, L]


def check_consecutive_edges(G, candidate_list, directed=False):
    missing = []
    for i in range(len(candidate_list)-1):
        u = candidate_list[i]
        v = candidate_list[i+1]
        if directed:
            ok = G.has_edge(u, v)
        else:
            ok = G.has_edge(u, v) or G.has_edge(v, u)
        if not ok:
            missing.append((u, v))
    if missing:
        return False, missing
    return True, []


def check_path_spans_all_nodes(G, candidate_list):
    set_given = set(candidate_list)
    missing_nodes = [n for n in G.nodes() if n not in set_given]
    if missing_nodes:
        return False, missing_nodes
    return True, []


def diff_shortest_path(candidate, graph_json, directed=False):
    """
    candidate: list of node labels (in order)
    graph_json: cytoscape json for graph
    Return a dict of checks performed in order: {check_key: (verdict, params)}
    Stop after first failing check (but include all checks up to that point).
    """
    results = {}
    G = cytoscape_to_nx_graph(graph_json, directed=directed)

    # 1: nodes_exist
    v, p = check_nodes_exist(G, candidate)
    results["nodes_exist"] = (v, p)
    if not v:
        return results

    # 2: no_repeats
    v, p = check_no_repeats(candidate)
    results["no_repeats"] = (v, p)
    if not v:
        return results

    # 3: correct_length
    v, p = check_correct_length(G, candidate)
    results["correct_length"] = (v, p)
    if not v:
        return results

    # 4: consecutive_edges_exist
    v, p = check_consecutive_edges(G, candidate, directed=directed)
    results["consecutive_edges_exist"] = (v, p)
    if not v:
        return results

    # 5: path_spans_all_nodes (redundant mostly if correct_length passed, but keep)
    v, p = check_path_spans_all_nodes(G, candidate)
    results["path_spans_all_nodes"] = (v, p)

    return results
