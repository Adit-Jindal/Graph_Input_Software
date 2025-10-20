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

@app.route("/api/questions")
def get_questions():
    data = load_questions()
    return jsonify(data)

@app.route("/api/submit_answer", methods=["POST"])
def submit_answer():
    data = request.get_json()
    user_graph = parse_input(data["answer"], data["input_type"])
    correct_graph = parse_input(data["solution"], data["input_type"])
    result = compare_graphs(user_graph, correct_graph)
    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)
