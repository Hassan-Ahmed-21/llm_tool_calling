import requests

def get_coordinates(city_name):
    """
    Fetches the latitude and longitude for a given city name using Open-Meteo Geocoding API.
    """
    try:
        url = "https://geocoding-api.open-meteo.com/v1/search"
        params = {"name": city_name, "count": 1, "language": "en", "format": "json"}
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        if "results" in data and len(data["results"]) > 0:
            result = data["results"][0]
            return result["latitude"], result["longitude"], result.get("country", "")
        else:
            return None, None, None
            
    except Exception as e:
        print(f"Error fetching coordinates: {e}")
        return None, None, None

def get_current_weather(city_name: str):
    """
    Get the current weather for a specific city.
    
    Args:
        city_name: The name of the city (e.g., 'London', 'Karachi').
    """
    print(f"[Tool Calling] Fetching weather for: {city_name}")
    
    lat, lon, country = get_coordinates(city_name)
    
    if lat is None:
        return f"Could not find coordinates for city: {city_name}"
        
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": lat,
            "longitude": lon,
            "current_weather": "true"
        }
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        current_weather = data.get("current_weather", {})
        temp = current_weather.get("temperature")
        windspeed = current_weather.get("windspeed")
        
        return {
            "city": city_name,
            "country": country,
            "temperature": f"{temp}°C",
            "wind_speed": f"{windspeed} km/h",
            "coordinates": f"({lat}, {lon})"
        }
        
    except Exception as e:
        return f"Error fetching weather data: {e}"

def compare_weather(city_a: str, city_b: str):
    """
    Compare the weather between two cities.
    """
    data_a = get_current_weather(city_a)
    data_b = get_current_weather(city_b)
    
    return {
        "city_a": data_a,
        "city_b": data_b
    }
