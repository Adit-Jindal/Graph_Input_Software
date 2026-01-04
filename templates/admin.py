import os, json, re
from flask import Blueprint, request, jsonify

admin_bp = Blueprint("admin", __name__)
DATA_DIR = "./data"

def get_next_question_id():
    files = os.listdir(DATA_DIR)
    nums = []
    for f in files:
        m = re.match(r"question_(\d+)\.json", f)
        if m:
            nums.append(int(m.group(1)))
    return max(nums, default=0) + 1

@admin_bp.route("/admin/save_question", methods=["POST"])
def save_question():
    data = request.json
    qid = get_next_question_id()

    input_type = data["input_type"]

    # ----------------------------
    # Build cytoscape graph
    # ----------------------------
    nodes = [{"data": {"id": n}} for n in data.get("nodes", [])]

    edges = [{
        "data": {
            "source": e["source"],
            "target": e["target"],
            "position": e.get("position"),
            "weight": e.get("weight")
        }
    } for e in data.get("edges", [])]

    # ----------------------------
    # Parse solution by input_type
    # ----------------------------
    raw_solution = data.get("solution")
    solution = None

    if input_type in ["mst", "hamiltonian", "eulerian"]:
        solution = None

    elif input_type == "reconstruction":
        # Expect graph-like solution
        if raw_solution:
            nodes = [{"data": {"id": n}} for n in raw_solution.get("nodes", [])]
            edges = [{
                "data": {
                    "source": e["source"],
                    "target": e["target"],
                    "position": e.get("position"),
                    "weight": e.get("weight")
                }
            } for e in raw_solution.get("edges", [])]
            solution = {
                "elements": {
                    "nodes": nodes,
                    "edges": edges
                }
            }

    elif input_type == "bridges":
        # List of edges: [["A","B"], ["C","D"]]
        solution = []
        for e in raw_solution or []:
            if isinstance(e, list) and len(e) == 2:
                solution.append({"source": str(e[0]), "target": str(e[1])})

    elif input_type in [
        "preorder", "inorder", "postorder",
        "shortest_cycle", "longest_cycle",
        "shortest_path"
    ]:
        # List of nodes
        solution = [str(v) for v in (raw_solution or [])]

    elif input_type == "given_cycle":
        # List of cycles (list of node lists)
        solution = []
        for cycle in raw_solution or []:
            if isinstance(cycle, list):
                solution.append([str(v) for v in cycle])

    else:
        return jsonify({"error": "Unknown input_type"}), 400

    # ----------------------------
    # Final question JSON
    # ----------------------------
    question_json = None
    if input_type == "reconstruction":
        question_json = {
            "id": qid,
            "input_type": input_type,
            "statement": data["statement"],
            "directed": data["directed"],
            "solution": solution,
        }
    else:
        question_json = {
            "id": qid,
            "input_type": input_type,
            "statement": data["statement"],
            "directed": data["directed"],
            "solution": solution,
            "graph": {
                "elements": {
                    "nodes": nodes,
                    "edges": edges
                }
            }
        }

    path = os.path.join(DATA_DIR, f"question_{qid}.json")
    with open(path, "w") as f:
        json.dump(question_json, f, indent=2)

    return jsonify({"message": f"Saved question_{qid}.json"})
