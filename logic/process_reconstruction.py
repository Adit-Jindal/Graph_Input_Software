from logic.reconstruct_compare import diff_reconstr

def process_reconstruction_submission(user_json, solution_json, hint_templates, difficulty):
    results = diff_reconstr(user_json, solution_json)

    # --- If all checks passed ---
    if all(v[0] for v in results.values()):
        return {
            "correct": True,
            "differences": [],
            "hints": ["Perfect! Your reconstruction is correct."]
        }

    # --- Define check order ---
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

    # --- Build hint list in order ---
    for key in check_order:
        if key not in results:
            continue

        verdict, params = results[key]
        template_data = hint_templates.get(key)
        if not template_data:
            continue

        # Determine text template version
        if verdict:  # Passed
            text_template = template_data.get("correct")
        else:  # Failed
            text_template = template_data.get("wrong")
            failed_key = key

        # Format hint text
        try:
            text = text_template.format(*params)
        except Exception:
            text = text_template

        hint_texts.append(text)
        filtered_differences.append({"label": key, "params": params, "passed": verdict})

        if not verdict:
            break  # Stop after first failure

    # --- Difficulty filtering ---
    if difficulty == "easy":
        # Show only the last (failed) hint
        hint_texts = [hint_texts[-1]] if hint_texts else []
    elif difficulty == "hard":
        # Show all collected hints (passed + failed)
        pass  # nothing to trim

    return {
        "correct": False,
        "differences": filtered_differences,
        "hints": hint_texts
    }
