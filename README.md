# 🌤️ Weather Logging Application

A command-line application to fetch, log, and manage weather data using the OpenWeather API.

## ✨ Features

- **Current Weather**: Get real-time weather data for any city
- **Log Management**: Store and manage weather logs in an SQLite database
- **Filtering**: View logs by city or date
- **Export**: Export weather data to CSV
- **Rich UI**: Beautiful terminal interface with rich text formatting

## 🚀 Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd weather_log_app
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up your API key**
   - The application comes with a default API key
   - For production use, create a `.env` file and add:
     ```
     OPENWEATHER_API_KEY=your_api_key_here
     ```

## 🛠️ Usage

Run the application:
```bash
python main.py
```

### Menu Options

1. **Get Current Weather**: Fetch and display current weather for a city
2. **View All Logs**: Display all logged weather data
3. **Filter Logs by City**: View logs for a specific city
4. **Filter Logs by Date**: View logs for a specific date (YYYY-MM-DD)
5. **Export Logs to CSV**: Save all logs to a CSV file
6. **Delete Logs**: Remove specific log entries
0. **Exit**: Close the application

## 📁 Project Structure

- `main.py`: Main application entry point
- `weather_api.py`: Handles OpenWeather API interactions
- `database.py`: Manages SQLite database operations
- `utils.py`: Helper functions
- `requirements.txt`: Python dependencies

## 📝 Notes

- The application uses SQLite for data storage (creates a `weather_logs.db` file)
- All temperatures are displayed in Celsius
- The application requires an active internet connection to fetch weather data

## 📄 License

This project is open source and available under the [MIT License](LICENSE).
