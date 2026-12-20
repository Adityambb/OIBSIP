from datetime import datetime,timedelta
import requests
import pytest
from weather_core import fetch_weather, convert, WeatherError, describe
import weather_web as web

class Response:
    def __init__(self,data,status=200): self.data=data; self.status_code=status
    def json(self): return self.data
    def raise_for_status(self):
        if self.status_code>=400: raise requests.HTTPError("error")

class Session:
    def __init__(self,*responses): self.responses=iter(responses)
    def get(self,*args,**kwargs):
        result=next(self.responses)
        if isinstance(result,Exception): raise result
        return result

def sample():
    time=datetime(2026,12,21,10,15)
    return {"timezone":"Asia/Kolkata","current":{"time":time.isoformat(),"temperature_2m":25,"relative_humidity_2m":61,"wind_speed_10m":12,"weather_code":0},
            "hourly":{"time":[(time.replace(minute=0)+timedelta(hours=h)).isoformat() for h in range(9)],"temperature_2m":[25]*9,"weather_code":[0]*9},
            "daily":{"time":[f"2026-12-{21+d}" for d in range(6)],"weather_code":[0]*6,"temperature_2m_max":[29]*6,"temperature_2m_min":[19]*6}}
def fixture_session():
    return Session(Response({"results":[{"name":"Kolkata","admin1":"West Bengal","country":"India","latitude":22.5,"longitude":88.3}]}),Response(sample()))

def test_forecast():
    w=fetch_weather("Kolkata",fixture_session())
    assert w["location"]=="Kolkata, West Bengal, India"
    assert w["humidity"]==61 and w["wind"]==12
    assert len(w["hourly"])==6 and len(w["daily"])==5
    assert convert(w["temperature"],"F")==77
    assert describe(95)[0]=="Thunderstorm"

@pytest.mark.parametrize("location,response,word",[("",Response({}),"Enter"),("Unknown",Response({}),"not found"),("Kolkata",Response({},401),"declined"),("Kolkata",requests.Timeout(),"timed out"),("Kolkata",requests.ConnectionError(),"reach")])
def test_weather_errors(location,response,word):
    with pytest.raises(WeatherError,match=word): fetch_weather(location,Session(response))

def test_web(monkeypatch):
    monkeypatch.setattr(web,"fetch_weather",lambda location:fetch_weather(location,fixture_session()))
    client=web.app.test_client()
    assert client.get("/").status_code==200
    assert client.get("/api/weather?location=Kolkata").json["temperature"]==25
    assert client.get("/api/weather").status_code==400
