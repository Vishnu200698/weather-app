from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import requests
import os

load_dotenv()  # Load .env file

app = Flask(__name__)

API_KEY = os.getenv("OPENWEATHER_API_KEY")  # ← Reads from .env file
BASE_URL = "https://api.openweathermap.org/data/2.5/"
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/weather", methods=["GET"])
def get_weather():
    city = request.args.get("city")
    if not city:
        return jsonify({"error": "City name is required"}), 400

    # Step 1: Get current weather
    weather_url = f"{BASE_URL}weather?q={city}&appid={API_KEY}&units=metric&lang=en"
    weather_res = requests.get(weather_url)

    if weather_res.status_code != 200:
        return jsonify({"error": f"City not found. Try adding country code like '{city},IN'"}), 404

    weather_data = weather_res.json()

    # Step 2: Get exact lat/lon from current weather result
    lat = weather_data["coord"]["lat"]
    lon = weather_data["coord"]["lon"]

    # Step 3: Use lat/lon for accurate 5-day forecast
    forecast_url = f"{BASE_URL}forecast?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"
    forecast_res = requests.get(forecast_url)

    if forecast_res.status_code != 200:
        return jsonify({"error": "Could not fetch forecast data"}), 500

    forecast_data = forecast_res.json()

    # Step 4: Extract one entry per day from forecast
    daily = {}
    for item in forecast_data["list"]:
        date = item["dt_txt"].split(" ")[0]
        if date not in daily:
            daily[date] = {
                "date": date,
                "temp": round(item["main"]["temp"]),
                "temp_min": round(item["main"]["temp_min"]),
                "temp_max": round(item["main"]["temp_max"]),
                "description": item["weather"][0]["description"],
                "icon": item["weather"][0]["icon"]
            }

    # Step 5: Return all data as JSON
    return jsonify({
        "city": weather_data["name"],
        "country": weather_data["sys"]["country"],
        "lat": lat,
        "lon": lon,
        "temp": round(weather_data["main"]["temp"]),
        "feels_like": round(weather_data["main"]["feels_like"]),
        "temp_min": round(weather_data["main"]["temp_min"]),
        "temp_max": round(weather_data["main"]["temp_max"]),
        "humidity": weather_data["main"]["humidity"],
        "pressure": weather_data["main"]["pressure"],
        "wind_speed": weather_data["wind"]["speed"],
        "visibility": weather_data.get("visibility", 0) // 1000,  # Convert to km
        "description": weather_data["weather"][0]["description"],
        "icon": weather_data["weather"][0]["icon"],
        "forecast": list(daily.values())[:5]
    })

if __name__ == "__main__":
    app.run(debug=True)