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

    # Build cytoscape graph
    nodes = [{"data": {"id": n}} for n in data["nodes"]]
    edges = [{
        "data": {
            "source": e["source"],
            "target": e["target"],
            "position": e["position"],
            "weight": e["weight"]
        }
    } for e in data["edges"]]

    question_json = {
        "id": qid,
        "input_type": data["input_type"],
        "statement": data["statement"],
        "directed": data["directed"],
        "solution": {},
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
