from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
from logic.question_manager import load_questions, get_question_by_id, save_question

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/questions")
def questions():
    return render_template("questions_list.html")

@app.route("/question/<int:qid>")
def question(qid):
    question = get_question_by_id(qid)
    if not question: return "Not found",404
    return render_template("question.html",question=question)

@app.route("/api/questions")
def api_questions(): return jsonify(load_questions())

@app.route("/api/submit_answer", methods=["POST"])
def submit_answer():
    data = request.json
    input_type = data.get("input_type")
    question_id = data.get("question_id")
    difficulty = data.get("difficulty", "medium")

    question = get_question_by_id(question_id)
    if not question:
        return jsonify({"error": "Question not found"})

    solution = question.get("solution", {})

    if input_type == "reconstruction":
        from logic.process_reconstruction import process_reconstruction_submission
        from logic.process_reconstruction import HINT_TEMPLATES  # now inside process_reconstruction
        result = process_reconstruction_submission(
            user_json=data["answer"],
            solution_json=solution,
            hint_templates=HINT_TEMPLATES,
            difficulty=difficulty
        )
    elif input_type == "hamiltonian_path":
        from logic.process_hamiltonian import process_hamiltonian_submission, HINT_TEMPLATES
        result = process_hamiltonian_submission(
            user_json=data["answer"],
            question_json=question,
            hint_templates=HINT_TEMPLATES,
            difficulty=difficulty
        )
    elif input_type == "shortest_path":
        from logic.process_shortest_path import process_shortest_path_submission, HINT_TEMPLATES
        result = process_shortest_path_submission(
            user_json=data["answer"],
            question_json=question,
            hint_templates=HINT_TEMPLATES,
            difficulty=difficulty
        )
    elif input_type == "longest_cycle":
        from logic.process_longest_cycle import process_longest_cycle_submission, HINT_TEMPLATES
        result = process_longest_cycle_submission(
            user_json=data["answer"],
            question_json=question,
            hint_templates=HINT_TEMPLATES,
            difficulty=difficulty
        )
    elif input_type == "shortest_cycle":
        from logic.process_shortest_cycle import process_shortest_cycle_submission, HINT_TEMPLATES
        result = process_shortest_cycle_submission(
            user_json=data["answer"],
            question_json=question,
            hint_templates=HINT_TEMPLATES,
            difficulty=difficulty
        )
    elif input_type == "given_cycle":
        from logic.process_given_cycle import process_given_cycle_submission, HINT_TEMPLATES
        result = process_given_cycle_submission(
            user_json=data["answer"],
            question_json=question,
            hint_templates=HINT_TEMPLATES,
            difficulty=difficulty
        )
    elif input_type == "eulerian_path":
        from logic.process_eulerian import process_eulerian_submission, HINT_TEMPLATES
        result = process_eulerian_submission(
            user_json=data["answer"],
            question_json=question,
            hint_templates=HINT_TEMPLATES,
            difficulty=difficulty
        )
    elif input_type == "inorder":
        from logic.process_inorder import process_inorder_submission, HINT_TEMPLATES
        result = process_inorder_submission(
            user_json=data["answer"],
            question_json=question,
            hint_templates=HINT_TEMPLATES,
            difficulty=difficulty
        )
    elif input_type == "preorder":
        from logic.process_preorder import process_preorder_submission, HINT_TEMPLATES
        result = process_preorder_submission(
            user_json=data["answer"],
            question_json=question,
            hint_templates=HINT_TEMPLATES,
            difficulty=difficulty
        )
    elif input_type == "postorder":
        from logic.process_postorder import process_postorder_submission, HINT_TEMPLATES
        result = process_postorder_submission(
            user_json=data["answer"],
            question_json=question,
            hint_templates=HINT_TEMPLATES,
            difficulty=difficulty
        )
    elif input_type == "bridges":
        from logic.process_bridges import process_bridges_submission, HINT_TEMPLATES
        result = process_bridges_submission(
            user_json=data["answer"],
            solution_json=solution,
            hint_templates=HINT_TEMPLATES,
            difficulty=difficulty
        )
    elif input_type == "mst":
        from logic.process_mst import process_mst_submission, HINT_TEMPLATES
        result = process_mst_submission(
            user_json=data["answer"],
            question_json=question,
            hint_templates=HINT_TEMPLATES,
            difficulty=difficulty
        )
    else:
        # For unimplemented input types, echo back the received answer and solution
        result = {
            "correct": None,
            "user_answer": data["answer"],
            "solution": solution,
            "message": "Answer received. Processing logic not yet implemented for this type."
        }
    

    return jsonify(result)

# --- Admin dashboard ---
@app.route("/admin")
def admin_dashboard():
    # questions = load_questions()
    return render_template("admin_question.html")

from templates.admin import admin_bp
app.register_blueprint(admin_bp)

# --- Admin: new question page ---
@app.route("/admin/new", methods=["GET", "POST"])
def admin_new_question():
    if request.method == "POST":
        q = request.json
        existing = load_questions()
        q["id"] = max([x["id"] for x in existing]+[0]) + 1
        save_question(q)
        return jsonify({"status": "success", "id": q["id"]})
    return render_template("admin_new.html")

if __name__ == "__main__":
    app.run(debug=True)