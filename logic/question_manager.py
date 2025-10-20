import json
import os

QUESTIONS_DIR = os.path.join(os.getcwd(), "data")

def load_questions():
    questions = []
    if not os.path.exists(QUESTIONS_DIR):
        os.makedirs(QUESTIONS_DIR)
    for filename in os.listdir(QUESTIONS_DIR):
        if filename.endswith(".json"):
            with open(os.path.join(QUESTIONS_DIR, filename), "r") as f:
                try:
                    questions.append(json.load(f))
                except:
                    print(f"Failed to load {filename}")
    return sorted(questions, key=lambda q: q["id"])

def get_question_by_id(qid):
    path = os.path.join(QUESTIONS_DIR, f"question_{qid}.json")
    if not os.path.exists(path):
        return None
    with open(path, "r") as f:
        return json.load(f)

def save_question(question):
    if not os.path.exists(QUESTIONS_DIR):
        os.makedirs(QUESTIONS_DIR)
    path = os.path.join(QUESTIONS_DIR, f"question_{question['id']}.json")
    with open(path, "w") as f:
        json.dump(question, f, indent=2)
