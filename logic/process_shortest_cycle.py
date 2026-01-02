# logic/process_shortest_cycle.py
from logic.shortest_cycle_compare import diff_shortest_cycle

HINT_TEMPLATES = {
    "nodes_exist": {
        "wrong": "Your answer contains nodes that do not exist in the graph: {0}.",
        "correct": "All nodes are part of the graph."
    },
    "no_repeats": {
        "wrong": "The following nodes are repeated in your cycle: {0}.",
        "correct": "Each node correctly appears only once."
    },
    "consecutive_edges_exist": {
        "wrong": "The path includes edges that do not exist in the graph: {0}.",
        "correct": "All edges in the path exist in the graph."
    },
    "correct_length": {
        "wrong": "The length of your cycle is incorrect. Expected length: {0}, your length: {1}.",
        "correct": "The length of your cycle is correct."
    },
    "path_spans_all_nodes": {
        "wrong": "Your cycle does not span all nodes. Missing nodes: {0}.",
        "correct": "Your cycle spans all nodes."
    }
}

def process_shortest_cycle_submission(user_json, question_json, hint_templates, difficulty):
    """
    user_json: list of edges selected by user [{source,target}, ...]
    solution_json: list of correct bridge edges [{source,target}, ...]
    """
    results = diff_shortest_cycle(user_json, question_json.get("graph", {}), question_json.get("solution", {}), directed=question_json.get("directed", False))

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
