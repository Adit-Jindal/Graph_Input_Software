# logic/process_bridges.py
from logic.mst_compare import diff_mst

HINT_TEMPLATES = {
    "correct_edge_count": {
        "wrong": "The MST should have {0} edges.",
        "correct": "Correct number of edges selected."
    },
    "edges_exist": {
        "wrong": "Some selected edges do not exist in the graph: {0}.",
        "correct": "All selected edges exist in the graph."
    },
    "is_connected": {
        "wrong": "The selected edges do not form a connected subgraph.",
        "correct": "The selected edges form a connected subgraph."
    },
    "acyclic": {
        "wrong": "The selected edges form a cycle.",
        "correct": "The selected edges form an acyclic subgraph."
    },
    "minimum_weight": {
        "wrong": "The total weight of your selection is {0}, but the MST has weight {1}.",
        "correct": "Your selection has the minimum possible weight."
    }
}

def process_mst_submission(user_json, question_json, hint_templates, difficulty):
    """
    user_json: list of edges selected by user [{source,target}, ...]
    solution_json: list of correct MST edges [{source,target}, ...]
    """
    results = diff_mst(user_json, question_json.get("graph", {}))

    correct = all(v[0] for v in results.values())

    # Prepare hints
    hint_texts = []
    filtered_differences = []

    check_order = [
        "correct_edge_count",
        "edges_exist",
        "is_connected",
        "acyclic",
        "minimum_weight"
    ]

    for key in check_order:
        if key not in results:
            continue
        verdict, params = results[key]
        template_data = hint_templates.get(key)
        if not template_data:
            continue
        text_template = template_data.get("correct") if verdict else template_data.get("wrong")
        try:
            text = text_template.format(*params)
        except Exception:
            text = text_template
        filtered_differences.append({"label": key, "params": params, "passed": verdict})
        hint_texts.append(text)
        # if not verdict:
        #     break  # stop after first failing hint for easy

    if difficulty == "easy" and hint_texts:
        hint_texts = [hint_texts[-1]]

    return {
        "correct": correct,
        "differences": filtered_differences,
        "hints": hint_texts
    }
