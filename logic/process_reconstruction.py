from logic.reconstruct_compare import diff_reconstr

def process_reconstruction_submission(user_json, solution_json, hint_templates, difficulty):
    differences = diff_reconstr(user_json, solution_json)

    # If no differences -> perfect
    if not differences:
        return {
            "correct": True,
            "differences": [],
            "hints": ["Perfect! Your reconstruction is correct."]
        }

    order = ["hard", "medium", "easy"]
    allowed_difficulties = order[order.index(difficulty):]
    # → e.g. if difficulty="medium", show easy + medium hints

    hint_texts = []
    filtered_differences = []

    for key, params in differences:
        template_data = hint_templates.get(key)
        if not template_data:
            continue

        level = template_data["difficulty"]
        if level not in allowed_difficulties:
            continue  # Skip hints harder than selected difficulty

        text_template = template_data["text"]
        try:
            hint_texts.append(text_template.format(*params))
        except Exception:
            hint_texts.append(text_template)

        filtered_differences.append({"label": key, "params": params, "difficulty": level})

    return {
        "correct": False,
        "differences": filtered_differences,
        "hints": hint_texts
    }