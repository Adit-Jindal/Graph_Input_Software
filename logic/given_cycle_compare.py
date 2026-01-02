# logic/given_cycle_compare.py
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
        wt = d.get("weight", 1)
        if src is None or tgt is None:
            continue
        G.add_edge(str(src), str(tgt), weight=wt)

    return G


def check_nodes_exist(G, candidate_list):
    missing_cycles = []
    for i in range(len(candidate_list)):
        ans = (candidate_list[i])
        misses = [v for v in ans if v not in G.nodes()]
        if misses:
            print(misses)
            missing_cycles.append(i+1)
    if missing_cycles:
        return False, [missing_cycles]
    return True, []


def check_no_repeats(candidate_list):
    rep = []
    for i in range(len(candidate_list)):
        ans = candidate_list[i]
        seen = set()
        duplicates = []
        for v in ans:
            if v in seen and v not in duplicates:
                duplicates.append(v)
            seen.add(v)
        if duplicates:
            rep.append(i+1)
    if rep:
        return False, [rep]
    return True, []


def check_correct_length(G, solution, candidate_list, directed=False):
    soln = solution[0]
    soln_wt = 0
    for i in range(len(soln)):
        u = str(soln[i])
        v = str(soln[(i + 1) % len(soln)])
        if directed:
            edge_data = G.get_edge_data(u, v)
        else:
            edge_data = G.get_edge_data(u, v) or G.get_edge_data(v, u)
        if edge_data:
            soln_wt += edge_data.get('weight', 1)
        else:
            soln_wt += 1  # default weight if not specified

    diff_ans = []
    for i in range(len(candidate_list)):
        ans = candidate_list[i]
        ans_wt = 0
        for j in range(len(ans)):
            u = str(ans[j])
            v = str(ans[(j + 1) % len(ans)])
            if directed:
                edge_data = G.get_edge_data(u, v)
            else:
                edge_data = G.get_edge_data(u, v) or G.get_edge_data(v, u)
            if edge_data:
                ans_wt += edge_data.get('weight', 1)
            else:
                ans_wt += 1  # default weight if not specified
        if ans_wt != soln_wt:
            diff_ans.append(i+1)
    if diff_ans:
        return False, [diff_ans]
    return True, []


def check_consecutive_edges(G, candidate_list, directed=False):
    invalid_cycles = []
    for j in range(len(candidate_list)):
        ans = candidate_list[j]
        missing = []
        for i in range(len(ans)):
            u = ans[i]
            v = ans[(i+1) % len(ans)]
            if directed:
                ok = G.has_edge(u, v)
            else:
                ok = G.has_edge(u, v) or G.has_edge(v, u)
            if not ok:
                missing.append((u, v))
        if missing:
            invalid_cycles.append(j+1)
    if invalid_cycles:
        return False, [invalid_cycles]
    return True, []


def check_count_cycles(candidate_list, solution):
    # Normalize candidate cycles to a set of frozensets (order-insensitive, unique)
    try:
        candidate_set_of_sets = set()
        for cycle in candidate_list:
            candidate_set_of_sets.add(frozenset(str(x) for x in cycle))

        solution_set_of_sets = set(frozenset(str(x) for x in cycle) for cycle in solution)
    except Exception:
        # Fallback: treat lengths
        soln_count = len(solution)
        cand_count = len(candidate_list)
        if cand_count != soln_count:
            return False, [cand_count, soln_count]
        return True, []

    if len(candidate_set_of_sets) != len(solution_set_of_sets):
        return False, [len(candidate_set_of_sets), len(solution_set_of_sets)]
    return True, []


def diff_given_cycle(candidate, graph_json, solution, directed=False):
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

    v, p = check_correct_length(G, solution, candidate, directed=directed)
    results["correct_length"] = (v, p)
    if not v:
        return results

    v, p = check_consecutive_edges(G, candidate, directed=directed)
    results["consecutive_edges_exist"] = (v, p)
    if not v:
        return results

    v, p = check_count_cycles(candidate, solution)
    results["cycles_count"] = (v, p)

    return results
