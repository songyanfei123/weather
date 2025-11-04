# Open Weather Explorer (Streamlit + Open‑Meteo API)

A GitHub‑ready Streamlit weather dashboard using the **Open‑Meteo** Forecast & Geocoding APIs — no API key required.

## Features
- City search with disambiguation
- Current conditions (temp, feels like, humidity, wind)
- 1–14 day daily forecast cards with weather icons
- Optional hourly temperature chart (matplotlib)
- Auto units (metric / imperial) and auto timezone
- Mini map pin for the selected location

## Local Run
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Push this folder to a new GitHub repo.
2. In Streamlit Cloud, select the repo and set **Main file path** to `app.py`.
3. Deploy.

## Data Source
- Open‑Meteo Forecast API: https://open-meteo.com/en/docs
- Open‑Meteo Geocoding API: https://open-meteo.com/en/docs/geocoding-api