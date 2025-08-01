import os
import sys
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, IntPrompt
from rich.table import Table
from datetime import datetime

# Import our modules
from weather_api import WeatherAPI
from database import WeatherDatabase
from utils import display_table, get_user_confirmation, validate_date, export_to_csv

# Initialize console
console = Console()

class WeatherApp:
    def __init__(self):
        """Initialize the Weather Application."""
        self.db = WeatherDatabase()
        self.api = WeatherAPI("0a4a10abf5981c84b197bfa40db5a652")  # Using the provided API key
        self.running = True

    def clear_screen(self):
        """Clear the console screen."""
        os.system('cls' if os.name == 'nt' else 'clear')

    def display_header(self):
        """Display the application header."""
        self.clear_screen()
        console.print(
            Panel.fit(
                "[bold cyan]🌤️ Weather Logging Application[/bold cyan]",
                border_style="blue"
            )
        )

    def display_menu(self):
        """Display the main menu and get user choice."""
        menu = """
        [b]1.[/b] Get Current Weather
        [b]2.[/b] View All Logs
        [b]3.[/b] Filter Logs by City
        [b]4.[/b] Filter Logs by Date
        [b]5.[/b] Export Logs to CSV
        [b]6.[/b] Delete Logs
        [b]0.[/b] Exit

        Enter your choice: """
        
        try:
            choice = IntPrompt.ask(menu, choices=["0", "1", "2", "3", "4", "5", "6"])
            return choice
        except KeyboardInterrupt:
            return 0

    def get_current_weather(self):
        """Get and display current weather for a city."""
        self.display_header()
        console.print("[bold]Get Current Weather[/bold]\n")
        
        city = Prompt.ask("Enter city name")
        if not city:
            console.print("[yellow]City name cannot be empty.[/yellow]")
            input("\nPress Enter to continue...")
            return
        
        weather_data = self.api.get_weather(city)
        if weather_data:
            self.api.display_weather(weather_data)
            
            # Save to database
            if get_user_confirmation("Do you want to save this weather data to the database?"):
                self.db.add_weather_log(
                    city=weather_data['city'],
                    temperature=weather_data['temperature'],
                    condition=weather_data['condition']
                )
                console.print("[green]✓ Weather data saved to database![/green]")
            
            # Get past 7 day and future 7 day weather data
            console.print("\n[bold]Fetching 7-day weather data...[/bold]")
            past_7_day_data = self.api.get_7_day_weather_data(city, -7)
            future_7_day_data = self.api.get_7_day_weather_data(city, 7)
            
            if past_7_day_data and future_7_day_data:
                try:
                    import plotext as plt
                    
                    # Clear any previous plots
                    plt.clear_figure()
                    plt.clear_terminal()
                    
                    # Set up the plot
                    plt.title(f"7-Day Weather Forecast for {city}")
                    plt.xlabel("Date")
                    plt.ylabel("Temperature (°C)")
                    plt.plot_size(80, 20)
                    
                    # Plot past data
                    if 'note' in past_7_day_data:
                        console.print(f"[yellow]Note: {past_7_day_data['note']}[/yellow]")
                    
                    # Plot future data
                    plt.plot(future_7_day_data['dates'], future_7_day_data['temperatures'], 
                            label="Forecast", color="blue")
                    
                    # If we have actual past data (not just dummy data)
                    if 'note' not in past_7_day_data:
                        plt.plot(past_7_day_data['dates'], past_7_day_data['temperatures'], 
                                label="Past Week", color="red")
                    
                    # Add legend and show plot
                    plt.show()
                    
                except ImportError:
                    console.print("[yellow]plotext not available. Install with 'pip install plotext' for visualizations.[/yellow]")
                    
                    # Fallback to text display
                    console.print("\n[bold]7-Day Forecast:[/bold]")
                    for date, temp in zip(future_7_day_data['dates'], future_7_day_data['temperatures']):
                        console.print(f"{date}: {temp}°C")
            
            input("\nPress Enter to continue...")

    def view_all_logs(self):
        """Display all weather logs."""
        self.display_header()
        console.print("[bold]All Weather Logs[/bold]\n")
        
        logs = self.db.get_all_logs()
        self.db.display_logs(logs, "Weather Logs")
        
        input("\nPress Enter to continue...")

    def filter_logs_by_city(self):
        """Filter and display logs by city."""
        
        self.display_header()
        console.print("[bold]Filter Logs by City[/bold]\n")
        
        city = Prompt.ask("Enter city name to filter by")
        if not city:
            console.print("[yellow]City name cannot be empty.[/yellow]")
        else:
            logs = self.db.get_logs_by_city(city)
            self.db.display_logs(logs, f"Weather Logs for {city}")
        
        input("\nPress Enter to continue...")

    def filter_logs_by_date(self):
        """Filter and display logs by date."""
        self.display_header()
        console.print("[bold]Filter Logs by Date[/bold]\n")
        
        date_str = Prompt.ask("Enter date (YYYY-MM-DD)")
        if not validate_date(date_str):
            console.print("[red]Invalid date format. Please use YYYY-MM-DD.[/red]")
        else:
            logs = self.db.get_logs_by_date(date_str)
            self.db.display_logs(logs, f"Weather Logs for {date_str}")
        
        input("\nPress Enter to continue...")

    def export_logs_to_csv(self):
        """Export logs to a CSV file."""
        self.display_header()
        console.print("[bold]Export Logs to CSV[/bold]\n")
        
        logs = self.db.get_all_logs()
        if not logs:
            console.print("[yellow]No logs to export.[/yellow]")
            input("\nPress Enter to continue...")
            return
        
        filename = Prompt.ask("Enter filename (default: weather_export.csv)", default="weather_export.csv")
        if not filename.endswith('.csv'):
            filename += '.csv'
        
        export_to_csv(logs, filename)
        input("\nPress Enter to continue...")

    def delete_logs(self):
        """Delete logs from the database."""
        self.display_header()
        console.print("[bold]Delete Logs[/bold]\n")
        
        logs = self.db.get_all_logs()
        if not logs:
            console.print("[yellow]No logs to delete.[/yellow]")
            input("\nPress Enter to continue...")
            return
        
        self.db.display_logs(logs, "Current Logs")
        
        try:
            log_id = IntPrompt.ask("\nEnter the ID of the log to delete (or 0 to cancel)", default=0)
            if log_id == 0:
                return
                
            if get_user_confirmation(f"Are you sure you want to delete log #{log_id}?"):
                if self.db.delete_log(log_id):
                    console.print(f"[green]✓ Log #{log_id} deleted successfully![/green]")
                else:
                    console.print(f"[red]Error: Could not delete log #{log_id}.[/red]")
        except KeyboardInterrupt:
            return
        
        input("\nPress Enter to continue...")

    def run(self):
        """Run the main application loop."""
        while self.running:
            try:
                self.display_header()
                choice = self.display_menu()
                
                if choice == 0:
                    self.running = False
                elif choice == 1:
                    self.get_current_weather()
                elif choice == 2:
                    self.view_all_logs()
                elif choice == 3:
                    self.filter_logs_by_city()
                elif choice == 4:
                    self.filter_logs_by_date()
                elif choice == 5:
                    self.export_logs_to_csv()
                elif choice == 6:
                    self.delete_logs()
                    
            except KeyboardInterrupt:
                self.running = False
            except Exception as e:
                console.print(f"[red]An error occurred: {str(e)}[/red]")
                input("\nPress Enter to continue...")
        
        # Clean up
        self.db.close()
        console.print("\n[green]Thank you for using the Weather Logging Application![/green]")


if __name__ == "__main__":
    try:
        app = WeatherApp()
        app.run()
    except KeyboardInterrupt:
        print("\nApplication terminated by user.")
        sys.exit(0)
    except Exception as e:
        console.print(f"[bold red]Fatal error:[/bold red] {str(e)}")
        sys.exit(1)
