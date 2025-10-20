import json
import os

DATA_PATH = os.path.join("data", "questions.json")

def load_questions():
    with open(DATA_PATH, "r") as f:
        return json.load(f)

def get_question_by_id(qid):
    questions = load_questions()
    for q in questions:
        if q["id"] == qid:
            return q
    return None
