from logic.reconstruct_compare import diff_reconstr

# Hint templates now defined here, no longer in question JSON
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

def process_reconstruction_submission(user_json, solution_json, difficulty):
    """
    Compare user's reconstruction with solution and generate hints.
    """
    results = diff_reconstr(user_json, solution_json)

    check_order = [
        "reconst_missing_nodes",
        "reconst_cycle_exists",
        "reconst_incorrect_root",
        "reconst_parent_child_pairs",
        "reconst_child_nodes_order"
    ]

    hint_texts = []
    filtered_differences = []
    failed_key = None

    for key in check_order:
        if key not in results: 
            continue
        verdict, params = results[key]
        template_data = HINT_TEMPLATES.get(key, {})
        text_template = template_data.get("correct" if verdict else "wrong", key)
        try:
            text = text_template.format(*params)
        except:
            text = text_template
        hint_texts.append(text)
        filtered_differences.append({"label": key, "params": params, "passed": verdict})
        if not verdict:
            break  # Stop at first failed check

    if difficulty == "easy" and hint_texts:
        hint_texts = [hint_texts[-1]]  # Only last failed hint for easy

    correct = all(v[0] for v in results.values())
    return {
        "correct": correct,
        "differences": filtered_differences,
        "hints": hint_texts
    }
