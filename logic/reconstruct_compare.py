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

    return incorrect_pairs == 0, "" if incorrect_pairs==0 else "reconst_parent_child_pairs", [incorrect_pairs]


def detect_child_swap(G_true: nx.DiGraph, G_student: nx.DiGraph):
    """
    Detects left/right child swaps in a binary tree.
    Assumes:
    - Parent-child relationships are already correct
    - Edge attribute 'position' stores 'left' or 'right'
    """

    swapped_nodes = 0

    for parent in G_true.nodes:
        # True tree children with positions
        true_children = {
            data.get("position"): v
            for _, v, data in G_true.out_edges(parent, data=True)
            if data.get("position") in ("left", "right")
        }

        # Student tree children with positions
        student_children = {
            data.get("position"): v
            for _, v, data in G_student.out_edges(parent, data=True)
            if data.get("position") in ("left", "right")
        }

        # Only meaningful when both left and right exist
        if set(true_children.keys()) == {"left", "right"}:
            if set(student_children.keys()) != {"left", "right"}:
                continue  # structural issue handled elsewhere

            # Detect swap
            if (
                true_children["left"] == student_children["right"]
                and true_children["right"] == student_children["left"]
            ):
                swapped_nodes += 1

    if swapped_nodes > 0:
        return False, "reconst_child_nodes_order", [swapped_nodes]

    return True, "", []


def detect_child_swaps(G_true, G_student):
    """
    Detect left/right child swaps in a binary tree.
    Uses edge attribute 'position' ('left' or 'right').

    Returns:
        (bool, error_code, metadata)
    """

    swapped = 0

    for parent in G_true.nodes:
        # ---- Build left/right map for TRUE tree ----
        true_children = {
            "right": "right",
            "left": "left"
        }
        for _, child, data in G_true.out_edges(parent, data=True):
            pos = data.get("position")
            if pos in ("left", "right"):
                true_children[pos] = child

        # ---- Build left/right map for STUDENT tree ----
        student_children = {
            "right": "right",
            "left": "left"
        }
        for _, child, data in G_student.out_edges(parent, data=True):
            pos = data.get("position")
            if pos in ("left", "right"):
                student_children[pos] = child

        # ---- Detect swap ----
        if true_children["left"] != student_children["left"] or true_children["right"] != student_children["right"]:
            swapped += 1

    if swapped > 0:
        return False, "reconst_child_nodes_order", [swapped]

    return True, "", []


def diff_reconstr(input_json, solution_json):
    """
    Perform graph reconstruction comparison.
    Runs sequential checks and stops at first failure,
    but returns results for all tests run until that point.
    """
    Ga = read_and_convert_to_nx(input_json)
    Gs = read_and_convert_to_nx(solution_json)

    results = {}

    # --- 1️⃣ Node existence ---
    verdict, hint_key, params = nodes_check(set(Ga.nodes()), set(Gs.nodes()))
    results["reconst_missing_nodes"] = (verdict, params)
    if not verdict:
        return results

    # --- 2️⃣ Structure validity ---
    verdict, hint_key, params = edges_check(Ga)
    results["reconst_cycle_exists"] = (verdict, params)
    if not verdict:
        return results

    # --- Convert to treelib structures ---
    G_tree = nx_to_tr(Ga)
    Gs_tree = nx_to_tr(Gs)

    # --- 3️⃣ Root check ---
    verdict, hint_key, params = root_check(G_tree, Gs_tree)
    results["reconst_incorrect_root"] = (verdict, params)
    if not verdict:
        return results

    # --- 4️⃣ Parent-child pairs ---
    verdict, hint_key, params = parent_child_pairs(G_tree, Gs_tree)
    results["reconst_parent_child_pairs"] = (verdict, params)
    if not verdict:
        return results

    # --- 5️⃣ Child order check ---
    verdict, hint_key, params = detect_child_swaps(Ga, Gs)
    results["reconst_child_nodes_order"] = (verdict, params)

    return results
