from flask import Flask, jsonify, request, render_template, redirect, url_for
from flask_cors import CORS
import json, os
from logic.graph_compare import compare_graphs
from logic.graph_input_handler import parse_input
from logic.question_manager import load_questions, get_question_by_id, save_question

app = Flask(__name__)
CORS(app)

# --- Home page ---
@app.route("/")
def home():
    return render_template("index.html")

# --- Questions list page ---
@app.route("/questions")
def questions_list():
    return render_template("questions_list.html")

# --- Individual question page ---
@app.route("/question/<int:qid>")
def question_page(qid):
    question = get_question_by_id(qid)
    if not question:
        return "Question not found", 404
    return render_template("question.html", question=question)

# --- API: fetch all questions ---
@app.route("/api/questions")
def api_questions():
    data = load_questions()
    return jsonify(data)

# --- API: submit answer ---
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

    # Existing logic for reconstruction, list, cytoscape, number
    if input_type == "reconstruction":
        from logic.process_reconstruction import process_reconstruction_submission
        result = process_reconstruction_submission(
            user_json=data["answer"],
            solution_json=solution,
            hint_templates=question.get("hint_templates", {}),
            difficulty=difficulty
        )
    elif input_type == "cytoscape":
        from logic.graph_compare import process_graph_submission
        result = process_graph_submission(data["answer"], solution, question.get("hints", {}), difficulty)
    elif input_type == "list":
        from logic.list_compare import process_list_submission
        result = process_list_submission(data["answer"], solution, question.get("hints", {}), difficulty)
    elif input_type == "number":
        from logic.numeric_compare import process_number_submission
        result = process_number_submission(data["answer"], solution, question.get("hints", {}), difficulty)
    else:
        result = {"error": f"Unsupported input type: {input_type}"}

    return jsonify(result)

# --- Admin dashboard ---
@app.route("/admin")
def admin_dashboard():
    questions = load_questions()
    return render_template("admin_dashboard.html", questions=questions)

# --- Admin: new question page ---
@app.route("/admin/new", methods=["GET", "POST"])
def admin_new_question():
    if request.method == "POST":
        q = request.json
        # Ensure an ID
        existing = load_questions()
        q["id"] = max([x["id"] for x in existing]+[0]) + 1
        save_question(q)
        return jsonify({"status": "success", "id": q["id"]})
    return render_template("admin_new.html")