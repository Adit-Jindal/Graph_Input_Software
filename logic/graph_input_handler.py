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

def parse_adjacency_json(data):
    G = nx.Graph()
    for node, neighbors in data.items():
        for n in neighbors:
            G.add_edge(node, n)
    return G
