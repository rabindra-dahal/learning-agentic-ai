import json
from urllib.parse import quote
from urllib.request import Request, urlopen

def get_weather_real_time(city: str) -> str:
    geo_url = (
        "https://geocoding-api.open-meteo.com/v1/search"
        f"?name={quote(city)}&count=1&format=json"
    )
    geo_req = Request(geo_url, headers={"User-Agent": "learning-agentic-ai/1.0"})
    with urlopen(geo_req, timeout=10) as resp:
        geo = json.loads(resp.read().decode())

    if not geo.get("results"):
        return f"City not found: {city}"

    place = geo["results"][0]
    lat, lon = place["latitude"], place["longitude"]

    weather_url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
        "&timezone=auto"
    )
    weather_req = Request(weather_url, headers={"User-Agent": "learning-agentic-ai/1.0"})
    with urlopen(weather_req, timeout=10) as resp:
        current = json.loads(resp.read().decode())["current"]

    return (
        f"{place['name']}: {current['temperature_2m']}C, "
        f"humidity {current['relative_humidity_2m']}%, "
        f"wind {current['wind_speed_10m']} km/h (as of {current['time']})"
    )



def get_weather_manual(city: str) -> str:
    sample = {
        "butwal": "22C, clear",
        "kathmandu": "18C, partly cloudy",
    }
    return sample.get(city.lower(), f"No live data for {city}")


