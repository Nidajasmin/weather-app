from django.shortcuts import render
from .forms import CityForm
import requests
from datetime import datetime

# 🔑 Paste your actual OpenWeatherMap API key here
API_KEY = 'abc123def456yourREALkey789'


# Utility: Convert Unix timestamp to readable date
def convert_unix_to_date(timestamp):
    return datetime.utcfromtimestamp(timestamp).strftime('%a, %d %b')


# Home page: Form display
def home(request):
    form = CityForm()
    return render(request, 'home.html', {'form': form})


# GET weather data and forecast
def get_weather(request):
    if request.method == 'GET':
        form = CityForm(request.GET)

        if form.is_valid():
            city = form.cleaned_data['city']
            unit = form.cleaned_data['unit']

            # 🌍 Step 1: Geocoding API (with ,IN for Indian cities)
            geo_url = f"http://api.openweathermap.org/geo/1.0/direct?q={city},IN&limit=1&appid={API_KEY}"
            geo_response = requests.get(geo_url).json()

            print("Geo API response:", geo_response)  # Debug

            if not geo_response or not isinstance(geo_response, list) or len(geo_response) == 0:
                return render(request, 'home.html', {
                    'form': form,
                    'error': 'City not found or geolocation failed. Please try another city.'
                })

            lat = geo_response[0]['lat']
            lon = geo_response[0]['lon']

            # ☁️ Step 2: One Call Weather API
            weather_url = (
                f"https://api.openweathermap.org/data/2.5/onecall"
                f"?lat={lat}&lon={lon}&units={unit}&appid={API_KEY}"
            )
            weather_data = requests.get(weather_url).json()

            current = weather_data.get('current', {})
            alerts = weather_data.get('alerts', [])
            daily_forecast = weather_data.get('daily', [])[1:6]  # Next 5 days

            # ✅ Step 3: Current weather details
            weather = {
                'city': city.title(),
                'temperature': current.get('temp'),
                'description': current.get('weather', [{}])[0].get('description', '').title(),
                'icon': current.get('weather', [{}])[0].get('icon', ''),
                'humidity': current.get('humidity'),
                'wind_speed': current.get('wind_speed'),
                'uv_index': current.get('uvi'),
                'alert': alerts[0]['event'] if alerts else 'No active alerts',
                'unit': '°C' if unit == 'metric' else '°F'
            }

            # 📅 Step 4: 5-day forecast
            forecast = []
            for day_data in daily_forecast:
                forecast.append({
                    'date': convert_unix_to_date(day_data['dt']),
                    'temp': day_data['temp']['day'],
                    'description': day_data['weather'][0]['description'].title(),
                    'icon': day_data['weather'][0]['icon']
                })

            # ✅ Step 5: Show result
            return render(request, 'result.html', {
                'weather': weather,
                'forecast': forecast
            })

    # Show form again if not valid or GET
    return render(request, 'home.html', {'form': CityForm()})
