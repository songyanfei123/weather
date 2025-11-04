import requests
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
from datetime import datetime

st.set_page_config(page_title="Open Weather Explorer", page_icon="⛅", layout="wide")

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_ICONS = {
    0: "☀️", 1: "🌤️", 2: "⛅", 3: "☁️",
    45: "🌫️", 48: "🌫️",
    51: "🌦️", 53: "🌦️", 55: "🌧️",
    56: "🌧️", 57: "🌧️",
    61: "🌧️", 63: "🌧️", 65: "🌧️",
    66: "🌧️", 67: "🌧️",
    71: "🌨️", 73: "🌨️", 75: "❄️",
    77: "❄️",
    80: "🌧️", 81: "🌧️", 82: "⛈️",
    85: "🌨️", 86: "❄️",
    95: "⛈️", 96: "⛈️", 99: "⛈️"
}

WEATHER_DESC = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Depositing rime fog",
    51: "Light drizzle", 53: "Moderate drizzle", 55: "Dense drizzle",
    56: "Light freezing drizzle", 57: "Dense freezing drizzle",
    61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
    66: "Light freezing rain", 67: "Heavy freezing rain",
    71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow",
    77: "Snow grains",
    80: "Slight rain showers", 81: "Moderate rain showers", 82: "Violent rain showers",
    85: "Slight snow showers", 86: "Heavy snow showers",
    95: "Thunderstorm", 96: "Thunderstorm with slight hail", 99: "Thunderstorm with heavy hail"
}

def geocode(name: str, count: int = 5):
    params = {"name": name, "count": count, "language": "en", "format": "json"}
    r = requests.get(GEOCODE_URL, params=params, timeout=20)
    r.raise_for_status()
    js = r.json()
    return js.get("results", []) or []

def fetch_forecast(lat: float, lon: float, unit: str = "metric", days: int = 7):
    is_metric = unit == "metric"
    temp_unit = "celsius" if is_metric else "fahrenheit"
    wind_unit = "kmh" if is_metric else "mph"
    params = {
        "latitude": lat, "longitude": lon, "timezone": "auto",
        "current": ["temperature_2m","relative_humidity_2m","apparent_temperature","weathercode","wind_speed_10m","wind_direction_10m"],
        "hourly": ["temperature_2m","relative_humidity_2m","apparent_temperature","precipitation","weathercode","wind_speed_10m"],
        "daily": ["temperature_2m_max","temperature_2m_min","precipitation_sum","weathercode","wind_speed_10m_max"],
        "forecast_days": days,
        "temperature_unit": temp_unit,
        "wind_speed_unit": wind_unit,
        "precipitation_unit": "mm"
    }
    r = requests.get(FORECAST_URL, params=params, timeout=20)
    r.raise_for_status()
    return r.json()

st.title("⛅ Open Weather Explorer")
st.caption("Powered by **Open‑Meteo** (free, no API key). Search any city to view current conditions, hourly & daily forecast.")

with st.sidebar:
    st.header("📍 Location & Settings")
    q = st.text_input("City or place name", value=st.session_state.get("q","Seoul"))
    unit = st.radio("Units", options=[("Metric (°C, km/h)","metric"), ("Imperial (°F, mph)","imperial")], format_func=lambda x: x[0], index=0)
    days = st.slider("Forecast days", min_value=1, max_value=14, value=7)
    show_hourly = st.checkbox("Show hourly temperature chart", value=True)
    if st.button("Search", use_container_width=True):
        st.session_state["q"] = q

# Geocode and let user pick the exact match if multiple
results = geocode(q) if q else []
if not results:
    st.error("No results. Try a different city name.")
    st.stop()

# Let user choose among geocoding options
options = [
    f"{r['name']}, {r.get('admin1','')}, {r.get('country','')} (lat {r['latitude']:.2f}, lon {r['longitude']:.2f})".replace(" ,", "")
    for r in results
]
sel = st.selectbox("Did you mean…", options, index=0)
idx = options.index(sel)
place = results[idx]

col_a, col_b = st.columns([1,1])
with col_a:
    st.subheader(f"{place['name']}, {place.get('admin1','')}, {place.get('country','')}".replace(" ,", ""))
    st.caption(f"Lat {place['latitude']:.2f}, Lon {place['longitude']:.2f} • Elevation {place.get('elevation','?')} m")
with col_b:
    st.map(pd.DataFrame([{"lat": place["latitude"], "lon": place["longitude"]}]), use_container_width=True)

data = fetch_forecast(place["latitude"], place["longitude"], unit=unit[1], days=days)

# Current conditions
cur = data.get("current", {})
cc1, cc2, cc3, cc4 = st.columns(4)
cc1.metric("Temperature", f"{cur.get('temperature_2m','?')}°")
cc2.metric("Feels like", f"{cur.get('apparent_temperature','?')}°")
cc3.metric("Humidity", f"{cur.get('relative_humidity_2m','?')}%")
cc4.metric("Wind", f"{cur.get('wind_speed_10m','?')} { 'km/h' if unit[1]=='metric' else 'mph'}")

# Daily forecast cards
daily = data.get("daily", {})
if daily:
    st.subheader("7‑Day Outlook" if days>=7 else f"{days}‑Day Outlook")
    ddf = pd.DataFrame(daily)
    dcols = st.columns(min(len(ddf), 7))
    for i, (_, row) in enumerate(ddf.iterrows()):
        icon = WEATHER_ICONS.get(int(row["weathercode"]), "🌡️")
        desc = WEATHER_DESC.get(int(row["weathercode"]), "Weather")
        with dcols[i % len(dcols)]:
            with st.container(border=True):
                st.markdown(f"#### {icon} {desc}")
                dt = row["time"]
                try:
                    dlabel = datetime.fromisoformat(dt).strftime("%a, %b %d")
                except Exception:
                    dlabel = dt
                st.caption(dlabel)
                st.write(f"**High**: {row['temperature_2m_max']}°")
                st.write(f"**Low**: {row['temperature_2m_min']}°")
                st.write(f"**Rain**: {row.get('precipitation_sum',0)} mm")
                st.write(f"**Wind max**: {row.get('wind_speed_10m_max','?')} { 'km/h' if unit[1]=='metric' else 'mph'}")

# Hourly chart
hourly = data.get("hourly", {})
if show_hourly and hourly:
    st.subheader("Hourly Temperature")
    hdf = pd.DataFrame(hourly)
    try:
        hdf["time"] = pd.to_datetime(hdf["time"])
    except Exception:
        pass
    fig = plt.figure(figsize=(8,3))
    plt.plot(hdf["time"], hdf["temperature_2m"], linewidth=2)
    plt.title("Next hours")
    plt.xlabel("Time")
    plt.ylabel(f"Temperature (°{'C' if unit[1]=='metric' else 'F'})")
    plt.xticks(rotation=20)
    plt.grid(True, linestyle="--", alpha=0.4)
    st.pyplot(fig)

st.caption("Data: Open‑Meteo Forecast & Geocoding APIs • https://open-meteo.com/")