# logic/process_bridges.py
from logic.bridges_compare import diff_bridges

HINT_TEMPLATES = {
    "missing_bridges": {
        "wrong": "You missed {0} bridge edges: {1}.",
        "correct": "All bridge edges are included."
    },
    "extra_edges": {
        "wrong": "You selected {0} extra edges that are not bridges: {1}.",
        "correct": "No extra edges selected."
    }
}

def process_bridges_submission(user_json, solution_json, hint_templates, difficulty):
    """
    user_json: list of edges selected by user [{source,target}, ...]
    solution_json: list of correct bridge edges [{source,target}, ...]
    """
    results = diff_bridges(user_json, solution_json)

    correct = all(v[0] for v in results.values())

    # Prepare hints
    hint_texts = []
    filtered_differences = []

    check_order = ["missing_bridges", "extra_edges"]

    for key in check_order:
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
        if not verdict:
            break  # stop after first failing hint for easy

    if difficulty == "easy" and hint_texts:
        hint_texts = [hint_texts[-1]]

    return {
        "correct": correct,
        "differences": filtered_differences,
        "hints": hint_texts
    }
