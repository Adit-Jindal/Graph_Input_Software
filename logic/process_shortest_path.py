# logic/process_shortest_path.py
from logic.shortest_path_compare import diff_shortest_path

HINT_TEMPLATES = {
    "nodes_exist": {
        "wrong": "Your answer contains nodes that do not exist in the graph: {0}.",
        "correct": "All nodes are part of the graph."
    },
    "no_repeats": {
        "wrong": "The following nodes are repeated in your path: {0}.",
        "correct": "Each node correctly appears only once."
    },
    "consecutive_edges_exist": {
        "wrong": "The path includes edges that do not exist in the graph: {0}.",
        "correct": "All edges in the path exist in the graph."
    },
    "correct_length": {
        "wrong": "The length of your path is incorrect. Expected length: {0}, your length: {1}.",
        "correct": "The length of your path is correct."
    },
    "path_spans_all_nodes": {
        "wrong": "Your answer does not match the correct shortest path (the following nodes are at wrong indices): {0}.",
        "correct": "Your path spans all nodes correctly."
    }
}

def process_shortest_path_submission(user_json, question_json, hint_templates, difficulty):
    """
    user_json: list of edges selected by user [{source,target}, ...]
    solution_json: list of correct bridge edges [{source,target}, ...]
    """
    results = diff_shortest_path(user_json, question_json.get("graph", {}), question_json.get("solution", {}), directed=question_json.get("directed", False))

    correct = all(v[0] for v in results.values())

    # Prepare hints
    hint_texts = []
    filtered_differences = []

    check_order = ["nodes_exist",
                   "no_repeats",
                   "consecutive_edges_exist",
                   "correct_length",
                   "path_spans_all_nodes"]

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
