from flask import Flask, jsonify, render_template, request
from weather_core import fetch_weather, WeatherError
app=Flask(__name__)
@app.get("/")
def index(): return render_template("weather.html")
@app.get("/api/weather")
def weather():
    try: return jsonify(fetch_weather(request.args.get("location","")))
    except WeatherError as exc: return jsonify(error=str(exc)), 400
if __name__=="__main__": app.run(host="127.0.0.1",port=5001)
