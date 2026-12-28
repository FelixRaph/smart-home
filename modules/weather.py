from flask import Blueprint, jsonify

weather_bp = Blueprint("weather", __name__, url_prefix="/api")


@weather_bp.get("/weather")
def get_weather():
    return jsonify({
        "location": "Home",
        "temperature": 21,
        "condition": "Partly cloudy",
        "high": 24,
        "low": 17,
    })
