from flask import Blueprint, jsonify, request

from .storage import read_json, write_json

todos_bp = Blueprint("todos", __name__, url_prefix="/api")


def load_todos():
    data = read_json("todos.json", {"todos": []})
    if not isinstance(data, dict) or not isinstance(data.get("todos"), list):
        return {"todos": []}
    return data


def valid_text(value):
    return isinstance(value, str) and 1 <= len(value.strip()) <= 200


@todos_bp.get("/todos")
def get_todos():
    return jsonify(load_todos())


@todos_bp.post("/todos")
def create_todo():
    body = request.get_json(silent=True)
    if not isinstance(body, dict) or not valid_text(body.get("text")):
        return jsonify({"error": "Text must be between 1 and 200 characters"}), 400

    data = load_todos()
    todos = data["todos"]
    next_id = max((item.get("id", 0) for item in todos), default=0) + 1
    todo = {"id": next_id, "text": body["text"].strip(), "completed": False}
    todos.append(todo)
    write_json("todos.json", data)
    return jsonify(todo), 201


@todos_bp.patch("/todos/<int:todo_id>")
def update_todo(todo_id):
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify({"error": "Invalid request"}), 400

    data = load_todos()
    todo = next((item for item in data["todos"] if item.get("id") == todo_id), None)
    if todo is None:
        return jsonify({"error": "To-do not found"}), 404

    if "text" in body:
        if not valid_text(body["text"]):
            return jsonify({"error": "Text must be between 1 and 200 characters"}), 400
        todo["text"] = body["text"].strip()
    if "completed" in body:
        if not isinstance(body["completed"], bool):
            return jsonify({"error": "Completed must be true or false"}), 400
        todo["completed"] = body["completed"]

    write_json("todos.json", data)
    return jsonify(todo)


@todos_bp.delete("/todos/<int:todo_id>")
def delete_todo(todo_id):
    data = load_todos()
    original_count = len(data["todos"])
    data["todos"] = [item for item in data["todos"] if item.get("id") != todo_id]
    if len(data["todos"]) == original_count:
        return jsonify({"error": "To-do not found"}), 404
    write_json("todos.json", data)
    return "", 204
