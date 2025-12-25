import networkx as nx


def cytoscape_to_nx_graph(cy_json, directed=True):
    """Convert Cytoscape JSON to a NetworkX DiGraph, preserving edge attributes."""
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
        # copy edge attributes (like position)
        attrs = {k: v for k, v in d.items() if k not in ("source", "target")}
        G.add_edge(str(src), str(tgt), **attrs)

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


def check_correct_length(G, candidate_list):
    n = G.number_of_nodes()
    L = len(candidate_list)
    if L != n:
        return False, [n, L]
    return True, [n, L]


def find_root(G):
    roots = [n for n, d in G.in_degree() if d == 0]
    return roots


def build_inorder(G):
    """Return inorder traversal list for the tree encoded in G.
    Inorder: visit left subtree, then node, then right subtree.
    Edge attribute 'position' is used to distinguish left/right children.
    """
    roots = find_root(G)
    if len(roots) != 1:
        return None  # invalid tree
    root = roots[0]

    def get_children(node):
        kids = list(G.successors(node)) if G.is_directed() else [v for u, v in G.edges(node)]
        left = []
        right = []
        other = []
        for k in kids:
            data = G.get_edge_data(node, k) or {}
            pos = data.get('position')
            if pos == 'left':
                left.append(k)
            elif pos == 'right':
                right.append(k)
            else:
                other.append(k)
        return left, right, other

    order = []

    def dfs(u):
        left, right, other = get_children(u)
        # Visit left subtree
        for v in left:
            dfs(v)
        # Visit node
        order.append(str(u))
        # Visit right subtree
        for v in right:
            dfs(v)

    dfs(root)
    return order


def check_single_root(G):
    roots = find_root(G)
    if len(roots) != 1:
        return False, roots
    return True, [roots[0]]


def check_traversal_matches(candidate, G):
    expected = build_inorder(G)
    if expected is None:
        return False, ['invalid_tree', []]

    mismatches = []
    maxlen = max(len(candidate), len(expected))
    for i in range(maxlen):
        exp = expected[i] if i < len(expected) else None
        act = candidate[i] if i < len(candidate) else None
        # normalize to strings for comparison when possible
        exp_str = str(exp) if exp is not None else None
        act_str = str(act) if act is not None else None
        if exp_str != act_str:
            mismatches.append([act_str])

    if not mismatches:
        return True, []

    return False, [mismatches]


def diff_inorder(candidate, graph_json, directed=True):
    results = {}
    G = cytoscape_to_nx_graph(graph_json, directed=directed)

    v, p = check_nodes_exist(G, candidate)
    results['nodes_exist'] = (v, p)
    if not v:
        return results

    v, p = check_no_repeats(candidate)
    results['no_repeats'] = (v, p)
    if not v:
        return results

    v, p = check_correct_length(G, candidate)
    results['correct_length'] = (v, p)
    if not v:
        return results

    v, p = check_single_root(G)
    results['single_root'] = (v, p)
    if not v:
        return results

    v, p = check_traversal_matches(candidate, G)
    results['inorder_matches'] = (v, p)

    return results
