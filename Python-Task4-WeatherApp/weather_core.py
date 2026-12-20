"""No-key non-commercial Open-Meteo weather client with injectable HTTP transport."""
from datetime import datetime
import requests

GEO="https://geocoding-api.open-meteo.com/v1/search"
FORECAST="https://api.open-meteo.com/v1/forecast"

class WeatherError(Exception): pass

def describe(code):
    if code==0: return "Clear sky","☀","01d"
    if code in (1,2): return "Partly cloudy","⛅","02d"
    if code==3: return "Overcast","☁","04d"
    if code in (45,48): return "Fog","≋","50d"
    if code in (51,53,55,56,57): return "Drizzle","🌦","09d"
    if code in (61,63,65,66,67,80,81,82): return "Rain","☂","10d"
    if code in (71,73,75,77,85,86): return "Snow","❄","13d"
    if code in (95,96,99): return "Thunderstorm","⚡","11d"
    return "Unknown conditions","—","03d"

def convert(c,unit):
    return round(float(c)*9/5+32,1) if unit=="F" else round(float(c),1)

def get_json(session,url,params):
    try:
        response=session.get(url,params=params,timeout=10)
        if response.status_code==401 or response.status_code==403:
            raise WeatherError("The weather provider declined access. Check your network or API configuration.")
        response.raise_for_status()
        data=response.json()
        if data.get("error"): raise WeatherError("The provider rejected the request.")
        return data
    except requests.Timeout as exc: raise WeatherError("Weather service timed out. Try again.") from exc
    except (requests.RequestException, ValueError) as exc: raise WeatherError("Could not reach the weather provider. Check your network and try again.") from exc

def fetch_weather(location,session=requests):
    location=location.strip()
    if not location: raise WeatherError("Enter a city name or postal code.")
    if len(location)>120: raise WeatherError("Please enter a shorter location.")
    data=get_json(session,GEO,{"name":location,"count":1,"language":"en","format":"json"})
    if not data.get("results"): raise WeatherError("Location not found. Try city, state or country.")
    p=data["results"][0]
    w=get_json(session,FORECAST,{"latitude":p["latitude"],"longitude":p["longitude"],
        "current":"temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
        "hourly":"temperature_2m,weather_code","daily":"weather_code,temperature_2m_max,temperature_2m_min",
        "forecast_days":6,"timezone":"auto","wind_speed_unit":"kmh"})
    try:
        current=w["current"]; timestamp=datetime.fromisoformat(current["time"])
        hourly=w["hourly"]; daily=w["daily"]; hr=[]; days=[]
        for i,t in enumerate(hourly["time"]):
            if datetime.fromisoformat(t)>timestamp:
                desc,symbol,icon=describe(hourly["weather_code"][i])
                hr.append({"time":t,"temp":hourly["temperature_2m"][i],"description":desc,"symbol":symbol,"icon":icon})
            if len(hr)==6: break
        for i,t in enumerate(daily["time"][:5]):
            desc,symbol,icon=describe(daily["weather_code"][i])
            days.append({"date":t,"high":daily["temperature_2m_max"][i],"low":daily["temperature_2m_min"][i],"description":desc,"symbol":symbol,"icon":icon})
        desc,symbol,icon=describe(current["weather_code"])
        return {"location":", ".join(filter(None,(p.get("name"),p.get("admin1"),p.get("country")))),
                "time":current["time"],"timezone":w.get("timezone","local"),"temperature":current["temperature_2m"],
                "humidity":current["relative_humidity_2m"],"wind":current["wind_speed_10m"],
                "description":desc,"symbol":symbol,"icon":icon,"hourly":hr,"daily":days}
    except (KeyError,IndexError,TypeError,ValueError) as exc:
        raise WeatherError("The provider returned incomplete weather data.") from exc
