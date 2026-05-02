"""
weather_tool.py
---------------
LangChain @tool that fetches multi-day weather forecasts
from the OpenWeatherMap Forecast API (free tier, 5-day / 3-hour).
"""

import os
import requests
from datetime import datetime
from collections import Counter, defaultdict
from langchain_core.tools import tool


# ── Weather condition → (emoji, category) ────────────────────────────────────
CONDITION_MAP = {
    "clear sky":             ("☀️",  "sunny"),
    "few clouds":            ("🌤️",  "partly_cloudy"),
    "scattered clouds":      ("⛅",  "partly_cloudy"),
    "broken clouds":         ("🌥️",  "cloudy"),
    "overcast clouds":       ("☁️",  "cloudy"),
    "drizzle":               ("🌦️",  "drizzle"),
    "light rain":            ("🌦️",  "rainy"),
    "moderate rain":         ("🌧️",  "rainy"),
    "heavy intensity rain":  ("⛈️",  "stormy"),
    "thunderstorm":          ("⛈️",  "stormy"),
    "light snow":            ("🌨️",  "snowy"),
    "snow":                  ("❄️",  "snowy"),
    "mist":                  ("🌫️",  "foggy"),
    "fog":                   ("🌫️",  "foggy"),
    "haze":                  ("🌫️",  "foggy"),
}


def _get_icon(description: str) -> tuple:
    desc = description.lower()
    for key, val in CONDITION_MAP.items():
        if key in desc:
            return val
    return ("🌡️", "unknown")


@tool
def get_weather_forecast(city: str, days: int = 3) -> dict:
    """
    Fetch a multi-day weather forecast for any city in the world.

    Use this tool FIRST whenever the user asks about:
    - Travel plans or activities in a city
    - What the weather will be like
    - What to do, what to pack, or how to plan their time

    Args:
        city: City name (e.g., 'Mumbai', 'Tokyo', 'New York', 'Paris')
        days: Number of forecast days needed (1–5)

    Returns:
        Dictionary with city info and day-by-day weather including
        temperature, conditions, humidity, wind speed, and rainfall.
    """
    api_key = os.getenv("OPENWEATHERMAP_API_KEY")
    if not api_key:
        return {"error": "OPENWEATHERMAP_API_KEY is missing from environment variables."}

    days = max(1, min(days, 5))

    try:
        resp = requests.get(
            "https://api.openweathermap.org/data/2.5/forecast",
            params={"q": city, "appid": api_key, "units": "metric", "cnt": days * 8},
            timeout=10,
        )
        resp.raise_for_status()
        raw = resp.json()
    except requests.exceptions.HTTPError:
        if resp.status_code == 404:
            return {"error": f"City '{city}' not found. Try a different spelling."}
        return {"error": f"API error {resp.status_code}: {resp.text}"}
    except Exception as exc:
        return {"error": str(exc)}

    return _parse(raw, days)


def _parse(raw: dict, days: int) -> dict:
    """Aggregate 3-hour slots into daily summaries."""
    city_name = raw["city"]["name"]
    country   = raw["city"]["country"]

    daily: dict = defaultdict(list)
    for item in raw["list"]:
        dt  = datetime.fromtimestamp(item["dt"])
        key = dt.strftime("%Y-%m-%d")
        daily[key].append({
            "time":       dt.strftime("%H:%M"),
            "temp":       item["main"]["temp"],
            "feels_like": item["main"]["feels_like"],
            "humidity":   item["main"]["humidity"],
            "desc":       item["weather"][0]["description"],
            "wind_kmh":   round(item["wind"]["speed"] * 3.6, 1),
            "rain_mm":    item.get("rain", {}).get("3h", 0),
            "clouds":     item["clouds"]["all"],
        })

    forecast = []
    for date_str, slots in list(daily.items())[:days]:
        temps      = [s["temp"] for s in slots]
        most_desc  = Counter(s["desc"] for s in slots).most_common(1)[0][0]
        icon, ctype = _get_icon(most_desc)

        forecast.append({
            "date":         date_str,
            "day_name":     datetime.strptime(date_str, "%Y-%m-%d").strftime("%A, %d %b"),
            "temp_min":     round(min(temps), 1),
            "temp_max":     round(max(temps), 1),
            "description":  most_desc,
            "icon":         icon,
            "condition":    ctype,
            "humidity":     round(sum(s["humidity"]   for s in slots) / len(slots)),
            "wind_kmh":     round(sum(s["wind_kmh"]   for s in slots) / len(slots), 1),
            "rain_total_mm":round(sum(s["rain_mm"]    for s in slots), 1),
            "cloud_cover":  round(sum(s["clouds"]     for s in slots) / len(slots)),
            "hourly":       slots,
        })

    return {
        "city":     city_name,
        "country":  country,
        "days":     len(forecast),
        "forecast": forecast,
    }
