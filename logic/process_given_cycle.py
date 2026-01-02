# logic/process_given_cycle.py
from logic.given_cycle_compare import diff_given_cycle

HINT_TEMPLATES = {
    "nodes_exist": {
        "wrong": "The following indexed cycles in your answer contain nodes (counts given) that do not exist in the graph: {0}.",
        "correct": "All nodes are part of the graph."
    },
    "no_repeats": {
        "wrong": "The following indexed cycles in your answer contain repeated nodes (counts given): {0}.",
        "correct": "Each node correctly appears only once."
    },
    "consecutive_edges_exist": {
        "wrong": "The following cycles include edges that do not exist in the graph: {0}.",
        "correct": "All edges in the cycles exist in the graph."
    },
    "correct_length": {
        "wrong": "The following indexed cycles in your answer have incorrect lengths. {0}.",
        "correct": "The length of each answer is correct."
    },
    "cycles_count": {
        "wrong": "Your answer contains the wrong number of cycle: Expected count {1}, got {0}.",
        "correct": "Your path spans all required cycles correctly."
    }
}

def process_given_cycle_submission(user_json, question_json, hint_templates, difficulty):
    """
    user_json: list of edges selected by user [{source,target}, ...]
    solution_json: list of correct bridge edges [{source,target}, ...]
    """
    results = diff_given_cycle(user_json, question_json.get("graph", {}), question_json.get("solution", {}), directed=question_json.get("directed", False))

    correct = all(v[0] for v in results.values())

    # Prepare hints
    hint_texts = []
    filtered_differences = []

    check_order = ["nodes_exist",
                   "no_repeats",
                   "correct_length",
                   "consecutive_edges_exist",
                   "cycles_count"]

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
