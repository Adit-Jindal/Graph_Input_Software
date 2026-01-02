# logic/shortest_cycle_compare.py
import networkx as nx

def cytoscape_to_nx_graph(cy_json, directed=False):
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
        return False, [missing]
    return True, []


def check_no_repeats(candidate_list):
    seen = set()
    duplicates = []
    for v in candidate_list:
        if v in seen and v not in duplicates:
            duplicates.append(v)
        seen.add(v)
    if duplicates:
        return False, [duplicates]
    return True, []


def check_correct_length(solution, candidate_list):
    n = len(solution)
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
        return False, [missing]
    return True, []


def check_path_spans_all_nodes(solution, candidate_list):
    soln_nodes = set(solution)
    set_given = set(candidate_list)
    missing_nodes = [n for n in soln_nodes if n not in set_given]
    if missing_nodes:
        return False, [missing_nodes]
    return True, []


def diff_shortest_cycle(candidate, graph_json, solution, directed=False):
    results = {}
    G = cytoscape_to_nx_graph(graph_json, directed=directed)

    v, p = check_nodes_exist(G, candidate)
    results["nodes_exist"] = (v, p)
    if not v:
        return results

    v, p = check_no_repeats(candidate)
    results["no_repeats"] = (v, p)
    if not v:
        return results

    v, p = check_consecutive_edges(G, candidate, directed=directed)
    results["consecutive_edges_exist"] = (v, p)
    if not v:
        return results

    v, p = check_correct_length(solution, candidate)
    results["correct_length"] = (v, p)
    if not v:
        return results

    v, p = check_path_spans_all_nodes(solution, candidate)
    results["path_spans_all_nodes"] = (v, p)

    return results
