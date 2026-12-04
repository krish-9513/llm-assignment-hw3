import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("weather-utils")

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
WX_URL = "https://api.open-meteo.com/v1/forecast"

WMO = {0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
       45: "Fog", 51: "Light drizzle", 61: "Light rain", 63: "Moderate rain",
       65: "Heavy rain", 71: "Light snow", 73: "Moderate snow", 75: "Heavy snow",
       80: "Rain showers", 95: "Thunderstorm"}

async def _geocode(city: str):
    async with httpx.AsyncClient(timeout=15) as c:
        r = await c.get(GEO_URL, params={"name": city, "count": 1})
        r.raise_for_status()
        res = r.json().get("results")
    if not res:
        return None
    return res[0]["latitude"], res[0]["longitude"], f'{res[0]["name"]}, {res[0].get("country", "")}'

@mcp.tool()
async def get_current_weather(city: str) -> str:
    """Get the current weather (temperature in °C, humidity, wind, conditions) for a city.

    Args:
        city: City name, e.g. "Bloomington" or "Paris".
    """
    geo = await _geocode(city)
    if not geo:
        return f"Could not find city: {city}"
    lat, lon, name = geo
    async with httpx.AsyncClient(timeout=15) as c:
        r = await c.get(WX_URL, params={
            "latitude": lat, "longitude": lon, "timezone": "auto",
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code"})
        r.raise_for_status()
        cur = r.json()["current"]
    return (f"Current weather in {name}: {cur['temperature_2m']}°C, "
            f"{WMO.get(cur['weather_code'], 'Unknown conditions')}, "
            f"humidity {cur['relative_humidity_2m']}%, wind {cur['wind_speed_10m']} km/h.")

@mcp.tool()
async def get_forecast(city: str, days: int = 3) -> str:
    """Get a daily forecast (min/max °C and precipitation) for a city.

    Args:
        city: City name.
        days: Number of days to forecast (1-7).
    """
    days = max(1, min(days, 7))
    geo = await _geocode(city)
    if not geo:
        return f"Could not find city: {city}"
    lat, lon, name = geo
    async with httpx.AsyncClient(timeout=15) as c:
        r = await c.get(WX_URL, params={
            "latitude": lat, "longitude": lon, "timezone": "auto", "forecast_days": days,
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum"})
        r.raise_for_status()
        d = r.json()["daily"]
    lines = [f"{d['time'][i]}: {d['temperature_2m_min'][i]}–{d['temperature_2m_max'][i]}°C, "
             f"precip {d['precipitation_sum'][i]} mm" for i in range(len(d["time"]))]
    return f"{days}-day forecast for {name}:\n" + "\n".join(lines)

@mcp.tool()
def convert_temperature(value: float, from_unit: str, to_unit: str) -> str:
    """Convert a temperature between celsius, fahrenheit, and kelvin.

    Args:
        value: The temperature value.
        from_unit: "celsius", "fahrenheit", or "kelvin".
        to_unit: "celsius", "fahrenheit", or "kelvin".
    """
    f, t = from_unit.lower(), to_unit.lower()
    c = {"celsius": value, "fahrenheit": (value - 32) * 5/9, "kelvin": value - 273.15}.get(f)
    if c is None or t not in ("celsius", "fahrenheit", "kelvin"):
        return "Units must be celsius, fahrenheit, or kelvin."
    out = {"celsius": c, "fahrenheit": c * 9/5 + 32, "kelvin": c + 273.15}[t]
    return f"{value} {f} = {out:.2f} {t}"

if __name__ == "__main__":
    mcp.run(transport="stdio")