import networkx as nx
from logic.graph_input_handler import cytoscape_to_nx as read_and_convert_to_nx, nx_to_treelib_tree as nx_to_tr


def nodes_check(G_nodes, Gs_nodes):
    missing = len(Gs_nodes - G_nodes)
    if missing > 0:
        return False, 'reconst_missing_nodes', [missing]
    return True, '', []


def edges_check(G):
    if nx.is_tree(G):
        return True, '', []
    if not nx.is_directed_acyclic_graph(G):
        return False, 'reconst_cycle_exists', []
    if not nx.is_weakly_connected(G):
        return False, 'reconst_disconnected', []
    if not (len(nx.edges(G)) + 1 == len(nx.nodes(G))):
        return False, 'reconst_cycle_exists', []
    return True, '', []


def root_check(G_tree, Gs_tree):
    if G_tree.get_node(G_tree.root).tag != Gs_tree.get_node(Gs_tree.root).tag:
        return False, 'reconst_incorrect_root', [Gs_tree.get_node(Gs_tree.root).tag]
    return True, '', []

def parent_child_pairs(G_tree, Gs_tree):
    # Build a mapping from tag (label) to node in Gs_tree
    label_to_node_Gs = {node.tag: node for node in Gs_tree.all_nodes()}
    incorrect_pairs = 0

    for node in G_tree.all_nodes():
        if node.identifier == G_tree.root:
            continue  # Skip root node

        label = node.tag
        parent = G_tree.parent(node.identifier)
        if parent is None:
            continue  # Possibly root or orphan

        parent_label = parent.tag

        # Find corresponding node in Gs_tree by label
        if label not in label_to_node_Gs:
            print(f"Warning: label '{label}' not found in Gs_tree.")
            continue  # Or count as mismatch?

        gs_node = label_to_node_Gs[label]
        gs_parent = Gs_tree.parent(gs_node.identifier)

        if gs_parent is None:
            continue  # Root node in Gs_tree

        gs_parent_label = gs_parent.tag

        if parent_label != gs_parent_label:
            incorrect_pairs += 1

    return incorrect_pairs == 0, "" if incorrect_pairs==0 else "reconst_parent_child_pairs", incorrect_pairs



def child_swap(G_tree, Gs_tree):
    node_tags = [node.tag for node in G_tree.nodes.values()]
    swapped = 0
    for tag in node_tags:
        tr1 = G_tree.children(next((n for n in G_tree.nodes.values() if n.tag == tag), None).identifier)
        tr2 = Gs_tree.children(next((n for n in Gs_tree.nodes.values() if n.tag == tag), None).identifier)
        tr1 = [child.tag for child in tr1]
        tr2 = [child.tag for child in tr2]
        if tr1 != tr2:
            swapped += 1
    if swapped > 0:
        return False, 'reconst_child_nodes_order', [swapped]
    return True, '', []


def diff_reconstr(input_json, solution_json):
    """
    Perform graph reconstruction comparison.
    Early-stop for structural errors (not a tree),
    otherwise collect all valid logical differences.
    """
    G = read_and_convert_to_nx(input_json)
    Gs = read_and_convert_to_nx(solution_json)
    print("User nodes:", G.nodes())
    print("User edges:", G.edges(data=True))
    print("Solution nodes:", Gs.nodes())
    print("Solution edges:", Gs.edges(data=True))

    results = []

    # --- 1️⃣ Node existence ---
    verdict, hint_key, params = nodes_check(set(G.nodes()), set(Gs.nodes()))
    print("Nodes Check:", "✅ Passed" if verdict else f"❌ Failed - {hint_key}", params)
    if not verdict:
        results.append((hint_key, params))
        return results  # Can't continue meaningfully

    # --- 2️⃣ Structure validity ---
    verdict, hint_key, params = edges_check(G)
    print("Structure Check:", "✅ Passed" if verdict else f"❌ Failed - {hint_key}", params)
    if not verdict:
        results.append((hint_key, params))
        return results  # Not a valid tree, stop further analysis

    # --- Convert to treelib structures ---
    G_tree = nx_to_tr(G)
    Gs_tree = nx_to_tr(Gs)

    # --- 3️⃣ Root check ---
    verdict, hint_key, params = root_check(G_tree, Gs_tree)
    print("Root Check:", "✅ Passed" if verdict else f"❌ Failed - {hint_key}", params)
    if not verdict:
        results.append((hint_key, params))
        # root mismatch: we can still check other relationships

    # --- 4️⃣ Parent-child pairs ---
    verdict, hint_key, params = parent_child_pairs(G_tree, Gs_tree)
    print("Parent-Child Pairs Check:", "✅ Passed" if verdict else f"❌ Failed - {hint_key}", params)
    if not verdict:
        results.append((hint_key, params))

    # --- 5️⃣ Child order check ---
    verdict, hint_key, params = child_swap(G_tree, Gs_tree)
    print("Child Order Check:", "✅ Passed" if verdict else f"❌ Failed - {hint_key}", params)
    if not verdict:
        results.append((hint_key, params))

    return results
