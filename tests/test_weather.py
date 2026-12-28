import pytest

from app import create_app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    from modules import storage

    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    app = create_app({"TESTING": True})
    return app.test_client()


def test_default_weather_city(client):
    settings = client.get("/api/settings").get_json()
    assert settings["weather_city"] == {
        "name": "Amsterdam",
        "latitude": 52.3676,
        "longitude": 4.9041,
        "timezone": "Europe/Amsterdam",
    }


def test_save_weather_city_triggers_refresh(client, monkeypatch):
    from modules import weather

    refreshed = []
    monkeypatch.setattr(
        weather, "refresh_weather", lambda city: refreshed.append(city) or {}
    )

    city = {
        "name": "Rotterdam",
        "latitude": 51.9225,
        "longitude": 4.47917,
        "timezone": "Europe/Amsterdam",
    }
    response = client.put(
        "/api/settings", json={"name": "Felix", "theme": "dark", "weather_city": city}
    )

    assert response.status_code == 200
    assert response.get_json()["weather_city"] == city
    assert refreshed == [city]


def test_reject_invalid_weather_city(client):
    response = client.put(
        "/api/settings",
        json={
            "name": "Felix",
            "theme": "light",
            "weather_city": {"name": "Nowhere", "latitude": 200, "longitude": 20},
        },
    )
    assert response.status_code == 400


def test_city_search(client, monkeypatch):
    from modules import weather

    monkeypatch.setattr(
        weather,
        "search_cities",
        lambda query: [
            {
                "name": "Paris",
                "display_name": "Paris, Ile-de-France, France",
                "latitude": 48.8566,
                "longitude": 2.3522,
                "timezone": "Europe/Paris",
            }
        ],
    )

    response = client.post("/api/weather/search", json={"query": "Paris"})
    assert response.status_code == 200
    assert response.get_json()["cities"][0]["name"] == "Paris"


def test_weather_cache_is_marked_stale(client, tmp_path, monkeypatch):
    from modules import storage, weather

    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    storage.write_json(
        "weather.json",
        {
            "location": "Amsterdam",
            "temperature": 18,
            "condition": "Cloudy",
            "high": 20,
            "low": 14,
            "rain_chance": 30,
            "fetched_at": "2026-12-28T10:00:00+00:00",
            "stale": False,
        },
    )

    city = weather.DEFAULT_CITY
    monkeypatch.setattr(
        weather,
        "fetch_weather",
        lambda selected: (_ for _ in ()).throw(RuntimeError("offline")),
    )

    reading = weather.refresh_weather(city)
    assert reading["stale"] is True
    assert reading["temperature"] == 18
    assert reading["location"] == "Amsterdam"


def test_fetch_weather_includes_next_twelve_hourly_readings(monkeypatch):
    from modules import weather

    times = [f"2026-12-29T{hour:02d}:00" for hour in range(24)]
    monkeypatch.setattr(
        weather,
        "_http_json",
        lambda url: {
            "timezone": "Europe/Amsterdam",
            "current": {
                "time": "2026-12-29T10:15",
                "temperature_2m": 7.2,
                "weather_code": 2,
            },
            "hourly": {
                "time": times,
                "temperature_2m": [float(value) for value in range(24)],
                "weather_code": [2] * 24,
                "precipitation_probability": [10 + value for value in range(24)],
            },
            "daily": {
                "temperature_2m_max": [9.0],
                "temperature_2m_min": [3.0],
                "precipitation_probability_max": [25],
            },
        },
    )

    reading = weather.fetch_weather(weather.DEFAULT_CITY)

    assert len(reading["hourly"]) == 12
    assert reading["hourly"][0]["time"] == "2026-12-29T11:00"
    assert reading["hourly"][0]["temperature"] == 11
    assert reading["hourly"][0]["condition"] == "Partly cloudy"
