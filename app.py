from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import json
from logic.graph_compare import compare_graphs
from logic.graph_input_handler import parse_input
from logic.question_manager import load_questions, get_question_by_id

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/question/<int:qid>")
def question_page(qid):
    from logic.question_manager import get_question_by_id
    question = get_question_by_id(qid)
    if not question:
        return "Question not found", 404
    return render_template("question.html", question=question)


@app.route("/questions")
def questions_list():
    # Page renders a client-side filtered list based on query params
    return render_template("questions_list.html")

@app.route("/api/questions")
def get_questions():
    data = load_questions()
    return jsonify(data)

@app.route("/api/submit_answer", methods=["POST"])
def submit_answer():
    data = request.json
    # print("Received submission JSON:", data)
    input_type = data.get("input_type")
    # print("Raw input_type received:", repr(input_type))
    question_id = data.get("question_id", 1)
    difficulty = data.get("difficulty", "hard")

    question = get_question_by_id(question_id)
    solution = question["solution"]

    if input_type == "reconstruction":
        from logic.process_reconstruction import process_reconstruction_submission
        result = process_reconstruction_submission(
            user_json=data["answer"],
            solution_json=question.get("solution", {}),
            hint_templates=question.get("hint_templates", {}),
            difficulty=difficulty
        )

    elif input_type == "cytoscape":
        from logic.graph_compare import process_graph_submission
        result = process_graph_submission(data["answer"], solution, question["hints"], difficulty)

    elif input_type == "list":
        from logic.list_compare import process_list_submission
        result = process_list_submission(data["answer"], solution, question["hints"], difficulty)

    elif input_type == "number":
        from logic.numeric_compare import process_number_submission
        result = process_number_submission(data["answer"], solution, question["hints"], difficulty)

    else:
        result = {"error": f"Unsupported input type: {input_type}"}

    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True)
