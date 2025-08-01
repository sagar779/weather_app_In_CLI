import os
import requests
from typing import Dict, Optional
from rich.console import Console
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

console = Console()

class WeatherAPI:
    BASE_URL = "http://api.openweathermap.org/data/2.5/weather"
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the WeatherAPI with an optional API key."""
        self.api_key = api_key or os.getenv("OPENWEATHER_API_KEY")
        if not self.api_key:
            console.print(
                "[bold red]Error:[/bold red] No API key provided. "
                "Please set the OPENWEATHER_API_KEY environment variable or pass it as an argument."
            )
            raise ValueError("OpenWeather API key is required")

    def get_weather(self, city: str) -> Optional[Dict]:
        """
        Get current weather data for a city.
        
        Args:
            city (str): Name of the city
            
        Returns:
            Optional[Dict]: Weather data if successful, None otherwise
        """
        try:
            params = {
                'q': city,
                'appid': self.api_key,
                'units': 'metric',  # Get temperature in Celsius
            }
            
            response = requests.get(self.BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            return {
                'city': data['name'],
                'temperature': data['main']['temp'],
                'condition': data['weather'][0]['main'],
                'description': data['weather'][0]['description'],
                'humidity': data['main']['humidity'],
                'wind_speed': data['wind']['speed'],
            }
            
        except requests.exceptions.RequestException as e:
            console.print(f"[bold red]Error fetching weather data:[/bold red] {str(e)}")
            return None
        except (KeyError, IndexError) as e:
            console.print(f"[bold red]Error parsing weather data:[/bold red] {str(e)}")
            return None

    def get_7_day_weather_data(self, city: str, days: int) -> Dict:
        """
        Get weather data for the next or previous N days.
        
        Args:
            city (str): Name of the city
            days (int): Number of days (positive for future, negative for past)
            
        Returns:
            Dict: Weather data with dates and temperatures
        """
        try:
            # Get coordinates for the city
            geocode_url = f"http://api.openweathermap.org/geo/1.0/direct"
            geocode_params = {
                'q': city,
                'appid': self.api_key,
                'limit': 1
            }
            
            geocode_response = requests.get(geocode_url, params=geocode_params, timeout=10)
            geocode_response.raise_for_status()
            location_data = geocode_response.json()
            
            if not location_data:
                console.print(f"[red]Could not find location: {city}[/red]")
                return None
                
            lat = location_data[0]['lat']
            lon = location_data[0]['lon']
            
            if days > 0:  # Future forecast
                forecast_url = "http://api.openweathermap.org/data/2.5/forecast"
                params = {
                    'lat': lat,
                    'lon': lon,
                    'appid': self.api_key,
                    'units': 'metric',
                    'cnt': days
                }
                
                response = requests.get(forecast_url, params=params, timeout=10)
                response.raise_for_status()
                data = response.json()
                
                dates = []
                temps = []
                
                for item in data.get('list', []):
                    dates.append(item['dt_txt'])
                    temps.append(item['main']['temp'])
                
                return {
                    'dates': dates,
                    'temperatures': temps,
                    'city': city
                }
                
            else:  # Historical data (for demo purposes, we'll use current data)
                # Note: Historical data requires a paid subscription to OpenWeather API
                # For demo, we'll return dummy data
                from datetime import datetime, timedelta
                
                dates = []
                temps = []
                
                for i in range(abs(days)):
                    date = datetime.now() - timedelta(days=abs(days)-i)
                    dates.append(date.strftime('%Y-%m-%d'))
                    # Generate some dummy temperature data around the current temperature
                    current_temp = self.get_weather(city)['temperature']
                    temps.append(round(current_temp + (i - abs(days)/2), 1))
                
                return {
                    'dates': dates,
                    'temperatures': temps,
                    'city': city,
                    'note': 'Historical data is simulated for demo purposes. Actual historical data requires a paid subscription.'
                }
                
        except Exception as e:
            console.print(f"[red]Error getting 7-day data: {str(e)}[/red]")
            return None

    def display_weather(self, weather_data: Dict) -> None:
        """Display weather data in a formatted way."""
        if not weather_data:
            console.print("[yellow]No weather data to display.[/yellow]")
            return
            
        console.print("\n[bold cyan]🌤️ Current Weather[/bold cyan]")
        console.print(f"🏙️  [bold]City:[/bold] {weather_data['city']}")
        console.print(f"🌡️  [bold]Temperature:[/bold] {weather_data['temperature']}°C")
        console.print(f"🌤️  [bold]Condition:[/bold] {weather_data['condition']} ({weather_data['description']})")
        console.print(f"💧 [bold]Humidity:[/bold] {weather_data['humidity']}%")
        console.print(f"💨 [bold]Wind Speed:[/bold] {weather_data['wind_speed']} m/s\n")


# Example usage
if __name__ == "__main__":
    # For testing, you can pass the API key directly or set it in the environment
    api = WeatherAPI("0a4a10abf5981c84b197bfa40db5a652")  # Replace with your actual API key
    weather = api.get_weather("London")
    if weather:
        api.display_weather(weather)
