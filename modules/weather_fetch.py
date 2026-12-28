from .settings import load_settings
from .weather import refresh_weather

if __name__ == "__main__":
    city = load_settings()["weather_city"]
    refresh_weather(city)
