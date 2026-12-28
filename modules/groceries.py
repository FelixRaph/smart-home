from flask import Blueprint, jsonify, request

from .storage import read_json, write_json

groceries_bp = Blueprint("groceries", __name__, url_prefix="/api")


def load_groceries():
    data = read_json("groceries.json", {"groceries": []})
    if not isinstance(data, dict) or not isinstance(data.get("groceries"), list):
        return {"groceries": []}
    return data


def valid_name(value):
    return isinstance(value, str) and 1 <= len(value.strip()) <= 100


def valid_quantity(value):
    if value is None:
        return True
    return isinstance(value, str) and len(value.strip()) <= 50


@groceries_bp.get("/groceries")
def get_groceries():
    return jsonify(load_groceries())


@groceries_bp.post("/groceries")
def create_grocery():
    body = request.get_json(silent=True)
    if not isinstance(body, dict) or not valid_name(body.get("name")):
        return jsonify({"error": "Name must be between 1 and 100 characters"}), 400
    if not valid_quantity(body.get("quantity")):
        return jsonify({"error": "Quantity must be 50 characters or fewer"}), 400

    data = load_groceries()
    groceries = data["groceries"]
    next_id = max((item.get("id", 0) for item in groceries), default=0) + 1
    grocery = {
        "id": next_id,
        "name": body["name"].strip(),
        "quantity": body.get("quantity", "").strip() if body.get("quantity") is not None else "",
        "completed": False,
    }
    groceries.append(grocery)
    write_json("groceries.json", data)
    return jsonify(grocery), 201


@groceries_bp.patch("/groceries/<int:grocery_id>")
def update_grocery(grocery_id):
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify({"error": "Invalid request"}), 400

    data = load_groceries()
    grocery = next((item for item in data["groceries"] if item.get("id") == grocery_id), None)
    if grocery is None:
        return jsonify({"error": "Grocery not found"}), 404

    if "name" in body:
        if not valid_name(body["name"]):
            return jsonify({"error": "Name must be between 1 and 100 characters"}), 400
        grocery["name"] = body["name"].strip()
    if "quantity" in body:
        if not valid_quantity(body["quantity"]):
            return jsonify({"error": "Quantity must be 50 characters or fewer"}), 400
        grocery["quantity"] = body["quantity"].strip() if body["quantity"] is not None else ""
    if "completed" in body:
        if not isinstance(body["completed"], bool):
            return jsonify({"error": "Completed must be true or false"}), 400
        grocery["completed"] = body["completed"]

    write_json("groceries.json", data)
    return jsonify(grocery)


@groceries_bp.delete("/groceries/<int:grocery_id>")
def delete_grocery(grocery_id):
    data = load_groceries()
    original_count = len(data["groceries"])
    data["groceries"] = [item for item in data["groceries"] if item.get("id") != grocery_id]
    if len(data["groceries"]) == original_count:
        return jsonify({"error": "Grocery not found"}), 404
    write_json("groceries.json", data)
    return "", 204
