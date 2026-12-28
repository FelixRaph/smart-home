from flask import Blueprint, jsonify, request

from .storage import read_json, write_json

settings_bp = Blueprint("settings", __name__, url_prefix="/api")
DEFAULT_SETTINGS = {"name": "", "theme": "system"}


def load_settings():
    data = read_json("settings.json", DEFAULT_SETTINGS)
    if not isinstance(data, dict):
        return DEFAULT_SETTINGS.copy()
    result = DEFAULT_SETTINGS.copy()
    if isinstance(data.get("name"), str):
        result["name"] = data["name"][:50]
    if data.get("theme") in ("light", "dark", "system"):
        result["theme"] = data["theme"]
    return result


@settings_bp.get("/settings")
def get_settings():
    return jsonify(load_settings())


@settings_bp.put("/settings")
def update_settings():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify({"error": "Invalid request"}), 400

    name = body.get("name")
    theme = body.get("theme")
    if not isinstance(name, str) or len(name.strip()) > 50:
        return jsonify({"error": "Name must contain 50 characters or fewer"}), 400
    if theme not in ("light", "dark", "system"):
        return jsonify({"error": "Theme must be light, dark or system"}), 400

    settings = {"name": name.strip(), "theme": theme}
    write_json("settings.json", settings)
    return jsonify(settings)
