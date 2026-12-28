from flask import Blueprint, jsonify, request

from .storage import read_json, write_json

settings_bp = Blueprint("settings", __name__, url_prefix="/api")
DEFAULT_SETTINGS = {
    "name": "",
    "theme": "system",
    "weather_city": {
        "name": "Amsterdam",
        "latitude": 52.3676,
        "longitude": 4.9041,
        "timezone": "Europe/Amsterdam",
    },
}


def _valid_city(value):
    if not isinstance(value, dict):
        return None
    name = value.get("name")
    latitude = value.get("latitude")
    longitude = value.get("longitude")
    timezone_name = value.get("timezone")
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 100:
        return None
    if not isinstance(latitude, (int, float)) or not isinstance(
        longitude, (int, float)
    ):
        return None
    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        return None
    if timezone_name is not None and (
        not isinstance(timezone_name, str) or len(timezone_name) > 100
    ):
        return None
    return {
        "name": name.strip(),
        "latitude": float(latitude),
        "longitude": float(longitude),
        "timezone": timezone_name if timezone_name else "auto",
    }


def load_settings():
    data = read_json("settings.json", DEFAULT_SETTINGS)
    if not isinstance(data, dict):
        return DEFAULT_SETTINGS.copy()
    result = DEFAULT_SETTINGS.copy()
    if isinstance(data.get("name"), str):
        result["name"] = data["name"][:50]
    if data.get("theme") in ("light", "dark", "system"):
        result["theme"] = data["theme"]
    city = _valid_city(data.get("weather_city"))
    if city:
        result["weather_city"] = city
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

    current = load_settings()
    city = current["weather_city"]
    if "weather_city" in body:
        city = _valid_city(body["weather_city"])
        if city is None:
            return jsonify({"error": "Invalid weather city"}), 400

    settings = {"name": name.strip(), "theme": theme, "weather_city": city}
    write_json("settings.json", settings)

    if "weather_city" in body:
        from .weather import refresh_weather

        refresh_weather(city)

    return jsonify(settings)
