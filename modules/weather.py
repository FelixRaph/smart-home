import json
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime

from flask import Blueprint, jsonify, request

from .storage import read_json, write_json

weather_bp = Blueprint("weather", __name__, url_prefix="/api")

DEFAULT_CITY = {
    "name": "Amsterdam",
    "latitude": 52.3676,
    "longitude": 4.9041,
    "timezone": "Europe/Amsterdam",
}
WEATHER_CACHE = "weather.json"


def _http_json(url):
    request_object = urllib.request.Request(
        url, headers={"User-Agent": "smart-home/1.0"}
    )
    with urllib.request.urlopen(request_object, timeout=10) as response:
        if response.status != 200:
            raise RuntimeError("Weather service returned an error")
        return json.loads(response.read().decode("utf-8"))


def search_cities(query, count=5):
    query = query.strip()
    if not query:
        return []
    params = urllib.parse.urlencode(
        {"name": query, "count": count, "language": "en", "format": "json"}
    )
    data = _http_json("https://geocoding-api.open-meteo.com/v1/search?" + params)
    results = []
    for item in data.get("results", []):
        name = item.get("name")
        latitude = item.get("latitude")
        longitude = item.get("longitude")
        timezone_name = item.get("timezone")
        if not isinstance(name, str) or latitude is None or longitude is None:
            continue
        parts = [name]
        for field in ("admin1", "country"):
            value = item.get(field)
            if isinstance(value, str) and value and value not in parts:
                parts.append(value)
        results.append(
            {
                "name": name,
                "display_name": ", ".join(parts),
                "latitude": float(latitude),
                "longitude": float(longitude),
                "timezone": timezone_name if isinstance(timezone_name, str) else "auto",
            }
        )
    return results


def weather_condition(code):
    codes = {
        0: "Clear sky",
        1: "Mostly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        56: "Light freezing drizzle",
        57: "Dense freezing drizzle",
        61: "Light rain",
        63: "Rain",
        65: "Heavy rain",
        66: "Light freezing rain",
        67: "Heavy freezing rain",
        71: "Light snow",
        73: "Snow",
        75: "Heavy snow",
        77: "Snow grains",
        80: "Light rain showers",
        81: "Rain showers",
        82: "Heavy rain showers",
        85: "Light snow showers",
        86: "Heavy snow showers",
        95: "Thunderstorm",
        96: "Thunderstorm with hail",
        99: "Thunderstorm with heavy hail",
    }
    return codes.get(code, "Unknown")


def fetch_weather(city):
    params = urllib.parse.urlencode(
        {
            "latitude": city["latitude"],
            "longitude": city["longitude"],
            "current": "temperature_2m,weather_code",
            "hourly": "temperature_2m,weather_code,precipitation_probability",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "timezone": city.get("timezone") or "auto",
            "forecast_days": 1,
            "forecast_hours": 24,
        }
    )
    data = _http_json("https://api.open-meteo.com/v1/forecast?" + params)
    current = data.get("current", {})
    hourly = data.get("hourly", {})
    daily = data.get("daily", {})
    temperatures = daily.get("temperature_2m_max") or []
    lows = daily.get("temperature_2m_min") or []
    rain = daily.get("precipitation_probability_max") or []

    hourly_times = hourly.get("time") or []
    hourly_temperatures = hourly.get("temperature_2m") or []
    hourly_codes = hourly.get("weather_code") or []
    hourly_rain = hourly.get("precipitation_probability") or []
    current_time = current.get("time")

    start_index = 0
    if current_time:
        for index, time in enumerate(hourly_times):
            if time >= current_time:
                start_index = index
                break

    hourly_forecast = []
    for index in range(start_index, min(start_index + 12, len(hourly_times))):
        hourly_forecast.append(
            {
                "time": hourly_times[index],
                "temperature": round(hourly_temperatures[index])
                if index < len(hourly_temperatures)
                and hourly_temperatures[index] is not None
                else None,
                "condition": weather_condition(hourly_codes[index])
                if index < len(hourly_codes) and hourly_codes[index] is not None
                else "Unknown",
                "rain_chance": round(hourly_rain[index])
                if index < len(hourly_rain) and hourly_rain[index] is not None
                else None,
            }
        )

    return {
        "location": city["name"],
        "temperature": round(current["temperature_2m"]),
        "condition": weather_condition(current.get("weather_code")),
        "high": round(temperatures[0]) if temperatures else None,
        "low": round(lows[0]) if lows else None,
        "rain_chance": round(rain[0]) if rain else None,
        "hourly": hourly_forecast,
        "fetched_at": datetime.now(UTC).isoformat(),
        "stale": False,
        "timezone": city.get("timezone") or data.get("timezone"),
    }


def refresh_weather(city):
    try:
        reading = fetch_weather(city)
        write_json(WEATHER_CACHE, reading)
        return reading
    except (
        OSError,
        RuntimeError,
        KeyError,
        TypeError,
        json.JSONDecodeError,
        urllib.error.URLError,
    ) as error:
        cached = read_json(WEATHER_CACHE, {})
        if isinstance(cached, dict) and cached.get("fetched_at"):
            stale = dict(cached)
            stale["stale"] = True
            stale["fetch_error"] = str(error)
            return stale
        return {
            "location": city["name"],
            "temperature": None,
            "condition": "Weather unavailable",
            "high": None,
            "low": None,
            "rain_chance": None,
            "fetched_at": None,
            "stale": True,
            "fetch_error": str(error),
        }


@weather_bp.post("/weather/search")
def city_search():
    body = request.get_json(silent=True)
    query = body.get("query", "") if isinstance(body, dict) else ""
    if not isinstance(query, str):
        return jsonify({"error": "Search query must be text"}), 400
    if len(query.strip()) > 100:
        return jsonify(
            {"error": "Search query must contain 100 characters or fewer"}
        ), 400
    try:
        return jsonify({"cities": search_cities(query)})
    except (
        OSError,
        RuntimeError,
        json.JSONDecodeError,
        urllib.error.URLError,
    ) as error:
        return jsonify({"error": "City search unavailable", "details": str(error)}), 502


@weather_bp.get("/weather")
def get_weather():
    from .settings import load_settings

    city = load_settings().get("weather_city", DEFAULT_CITY)
    reading = refresh_weather(city)
    return jsonify(reading)


def fetch_and_cache_from_settings():
    from .settings import load_settings

    city = load_settings().get("weather_city", DEFAULT_CITY)
    return refresh_weather(city)
