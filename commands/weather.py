"""
Weather Command using wttr.in
"""
import requests
from config import settings

def get_weather(city=None):
    """Fetch weather for a city"""
    if not city:
        city = settings.WEATHER_CITY_DEFAULT
        
    try:
        # format=3 gives "Condition, Temp"
        url = f"https://wttr.in/{city}?format=3"
        response = requests.get(url)
        
        if response.status_code == 200:
            text = response.text.strip()
            # Clean up the output if needed
            return f"The weather in {city} is {text}."
        else:
            return "I couldn't fetch the weather data."
            
    except Exception as e:
        print(f"Weather error: {e}")
        return "Sorry, I had trouble checking the weather."
