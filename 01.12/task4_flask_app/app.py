import json
from pathlib import Path
from flask import Flask, jsonify, render_template

app = Flask(__name__)
STUDENTS_FILE = Path(__file__).parent / "students.json"


def load_students() -> list[dict]:
    with STUDENTS_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/api/students", methods=["GET"])
def get_students():
    students = load_students()
    return jsonify(students), 200


@app.route("/api/students/<int:student_id>", methods=["GET"])
def get_student_by_id(student_id: int):
    students = load_students()
    student = next((s for s in students if s.get("id") == student_id), None)
    if student is None:
        return jsonify({"error": f"Студент с ID {student_id} не найден"}), 404
    return jsonify(student), 200


@app.route("/api/students/adults", methods=["GET"])
def get_adult_students():
    students = load_students()
    adults = [s for s in students if s.get("age", 0) > 18]
    return jsonify(adults), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
