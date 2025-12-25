import networkx as nx
import json

def parse_input(data, input_type="cytoscape"):
    if input_type == "cytoscape":
        return parse_cytoscape_json(data)
    elif input_type == "adjacency":
        return parse_adjacency_json(data)
    else:
        raise ValueError("Unsupported input type")

def parse_cytoscape_json(data):
    G = nx.Graph()
    for el in data.get("elements", []):
        if "data" in el:
            d = el["data"]
            if "source" in d and "target" in d:
                G.add_edge(d["source"], d["target"])
            elif "id" in d:
                G.add_node(d["id"])
    return G

def cytoscape_to_nx(cy_data):
    """
    Convert Cytoscape JSON export to a NetworkX directed graph.
    Handles both simple graphs and trees.
    """
    # undirected = not any(
    #     e.get("data", {}).get("directed", True)
    #     for e in cy_data.get("elements", {}).get("edges", [])
    # )
            
    # G = nx.Graph() if undirected else nx.DiGraph()

    G = nx.DiGraph()

    # Add nodes
    for node in cy_data.get("elements", {}).get("nodes", []):
        node_data = node.get("data", {})
        node_id = str(node_data.get("id"))
        label = node_data.get("label", node_id)
        G.add_node(node_id, label=label)

    # Add edges
    for edge in cy_data.get("elements", {}).get("edges", []):
        edge_data = edge.get("data", {})
        src = str(edge_data.get("source"))
        tgt = str(edge_data.get("target"))
        edge_id = edge_data.get("id", f"{src}-{tgt}")
        # Try to detect left/right tags if present
        position = edge_data.get("position") or edge_data.get("relation")  # custom field
        G.add_edge(src, tgt, id=edge_id, position=position)

    return G

from treelib import Tree

def nx_to_treelib_tree(G: nx.DiGraph) -> Tree:
    """
    Converts a directed NetworkX graph (tree) into a Treelib Tree.
    Uses edge 'position' attribute to distinguish left/right children.
    """

    # Validate the tree
    roots = [n for n, d in G.in_degree() if d == 0]
    if len(roots) != 1:
        raise ValueError("Graph is not a valid tree (must have exactly one root).")

    root = roots[0]
    T = Tree()
    T.create_node(tag=G.nodes[root].get("label", root), identifier=root)

    def add_children(parent_id):
        # Gather children with edge metadata
        children = []
        for child in G.successors(parent_id):
            edge_data = G.get_edge_data(parent_id, child, {})
            pos = edge_data.get("position") or edge_data.get("relation")
            children.append((pos, child))

        # Sort children by left/right if possible
        left = [c for p, c in children if p == "left"]
        right = [c for p, c in children if p == "right"]
        others = [c for p, c in children if p not in ["left", "right"]]

        # Maintain left-right order
        ordered_children = left + others + right

        for child in ordered_children:
            label = G.nodes[child].get("label", child)
            T.create_node(tag=label, identifier=child, parent=parent_id)
            add_children(child)

    add_children(root)
    return T


def parse_adjacency_json(data):
    G = nx.Graph()
    for node, neighbors in data.items():
        for n in neighbors:
            G.add_edge(node, n)
    return G
