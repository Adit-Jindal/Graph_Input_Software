from logic.reconstruct_compare import diff_reconstr

HINT_TEMPLATES = {
    "reconst_missing_nodes": {
        "wrong": "Your tree is missing {0} nodes.",
        "correct": "Your tree has the correct number of nodes."
    },
    "reconst_cycle_exists": {
        "wrong": "Your structure has a cycle.",
        "correct": "Your structure has no cycles."
    },
    "reconst_incorrect_root": {
        "wrong": "Root node is incorrect — it should be {0}.",
        "correct": "Root node is correct."
    },
    "reconst_parent_child_pairs": {
        "wrong": "{0} vertices do not have correct parents.",
        "correct": "All parent-child relationships are correct."
    },
    "reconst_child_nodes_order": {
        "wrong": "Order of child nodes differs for {0} nodes.",
        "correct": "Child node order matches perfectly."
    }
}

def process_reconstruction_submission(user_json, solution_json, hint_templates, difficulty):
    results = diff_reconstr(user_json, solution_json)

    if all(v[0] for v in results.values()):
        return {"correct": True, "differences": [], "hints": ["Perfect! Your reconstruction is correct."]}

    check_order = [
        "reconst_missing_nodes",
        "reconst_cycle_exists",
        "reconst_incorrect_root",
        "reconst_parent_child_pairs",
        "reconst_child_nodes_order"
    ]

    hint_texts = []
    filtered_differences = []

    for key in check_order:
        if key not in results: continue
        verdict, params = results[key]
        template_data = hint_templates.get(key)
        if not template_data: continue
        text_template = template_data.get("correct") if verdict else template_data.get("wrong")
        try: text = text_template.format(*params)
        except Exception: text = text_template
        hint_texts.append(text)
        filtered_differences.append({"label": key, "params": params, "passed": verdict})
        if not verdict: break

    if difficulty == "easy" and hint_texts: hint_texts = [hint_texts[-1]]

    return {"correct": False, "differences": filtered_differences, "hints": hint_texts}
