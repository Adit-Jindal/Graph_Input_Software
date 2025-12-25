from logic.postorder_compare import diff_postorder

HINT_TEMPLATES = {
    "nodes_exist": {
        "wrong": "Your path contains nodes that do not exist in the graph: {0}.",
        "correct": "All nodes in your path exist in the graph."
    },
    "no_repeats": {
        "wrong": "Your path repeats nodes: {0}.",
        "correct": "No nodes are repeated in your path."
    },
    "correct_length": {
        "wrong": "Your path length is incorrect — graph has {0} nodes, but your path has {1}.",
        "correct": "Your path length matches the number of nodes."
    },
    "single_root": {
        "wrong": "The graph has more than one root or no root.",
        "correct": "The graph has a single root."
    },
    "postorder_matches": {
        "wrong": "Your answer does not match the postorder traversal (the following nodes are at wrong indices): {0}.",
        "correct": "Your path correctly covers all nodes of the graph."
    }
}

def process_postorder_submission(user_json, question_json, hint_templates, difficulty):
    """
    Evaluate a Postorder Traversal answer.

    Parameters:
        user_json: dict with key 'answer' or list itself — the user’s ordered node list
        question_json: dict containing 'graph' (cytoscape JSON)
        hint_templates: dict (from this module)
        difficulty: 'easy' or 'hard'
    """
    # Accept list directly or wrapped in dict
    if isinstance(user_json, dict) and "answer" in user_json:
        candidate = user_json["answer"]
    else:
        candidate = user_json

    if not isinstance(candidate, list):
        return {
            "correct": False,
            "differences": [],
            "hints": ["Invalid input format — expected an ordered list of node labels."]
        }

    # Compute differences
    results = diff_postorder(candidate, question_json.get("graph", {}))

    # If all checks passed
    if all(v[0] for v in results.values()):
        return {
            "correct": True,
            "differences": [],
            "hints": ["Perfect! Your Postorder Traversal is valid."]
        }

    # Ordered checks for progression
    check_order = [
        "nodes_exist",
        "no_repeats",
        "correct_length",
        "single_root",
        "postorder_matches"
    ]

    hint_texts = []
    filtered_differences = []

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

        hint_texts.append(text)
        filtered_differences.append({
            "label": key,
            "params": params,
            "passed": verdict
        })

        # Stop at first failing check
        if not verdict:
            break

    # Easy mode → only the first failing hint
    if difficulty == "easy" and hint_texts:
        hint_texts = [hint_texts[-1]]

    return {
        "correct": False,
        "differences": filtered_differences,
        "hints": hint_texts
    }
