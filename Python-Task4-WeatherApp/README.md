# Task 4 — Atmos Weather Dashboard

React dashboard using Flask and the real Open-Meteo geocoding and forecast API. Search by city or postal code; show the current weather description, temperature in Celsius/Fahrenheit, humidity and wind speed, next six hours and five-day outlook. Unit toggling updates all forecasts. Errors are displayed for invalid location, connectivity, provider errors and incomplete responses.

## Run

```bash
# Install the root requirements-dev.txt first
cd Python-Task4-WeatherApp
python weather_web.py
```

Open http://127.0.0.1:5001. A prebuilt React bundle is provided; rebuild from the repo root with `npm ci && npm run build`. The original JSX source is in `frontend/App.jsx`. Optional native GUI: `python main.py`; CLI: `python main.py --cli`.

Data provider: [Open-Meteo](https://open-meteo.com/), no-key, non-commercial access. This replaces the task's example key-based provider, with locally rendered weather symbols. ZIP code lookup depends on the provider's coverage; choose a more specific city when necessary. Weather is an estimate, not a safety-critical alert. Auto-location is not enabled; the user enters a city. Real internet access is required. Unit conversion and HTTP errors are checked by automated tests.

## Captured browser output

![Actual application screenshot](evidence/live-celsius.png)
