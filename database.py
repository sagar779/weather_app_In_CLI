import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
from rich.console import Console
from rich.table import Table

console = Console()

class WeatherDatabase:
    def __init__(self, db_name: str = 'weather_logs.db'):
        self.conn = sqlite3.connect(db_name)
        self.create_table()

    def create_table(self) -> None:
        """Create the weather_logs table if it doesn't exist."""
        query = """
        CREATE TABLE IF NOT EXISTS weather_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city TEXT NOT NULL,
            temperature REAL NOT NULL,
            condition TEXT NOT NULL,
            date_time TEXT NOT NULL
        )
        """
        self.conn.execute(query)
        self.conn.commit()

    def add_weather_log(self, city: str, temperature: float, condition: str) -> None:
        """Add a new weather log to the database."""
        query = """
        INSERT INTO weather_logs (city, temperature, condition, date_time)
        VALUES (?, ?, ?, ?)
        """
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.conn.execute(query, (city, temperature, condition, current_time))
        self.conn.commit()

    def get_all_logs(self) -> List[Dict]:
        """Retrieve all weather logs from the database."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM weather_logs ORDER BY date_time DESC")
        columns = [column[0] for column in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def get_logs_by_city(self, city: str) -> List[Dict]:
        """Retrieve weather logs for a specific city."""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM weather_logs WHERE city = ? ORDER BY date_time DESC",
            (city,)
        )
        columns = [column[0] for column in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def get_logs_by_date(self, date: str) -> List[Dict]:
        """Retrieve weather logs for a specific date (YYYY-MM-DD)."""
        cursor = self.conn.cursor()
        cursor.execute(
            """
            SELECT * FROM weather_logs 
            WHERE date(date_time) = date(?)
            ORDER BY date_time DESC
            """,
            (date,)
        )
        columns = [column[0] for column in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def delete_log(self, log_id: int) -> bool:
        """Delete a specific log by its ID."""
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM weather_logs WHERE id = ?", (log_id,))
            self.conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error:
            return False

    def display_logs(self, logs: List[Dict], title: str = "Weather Logs") -> None:
        """Display logs in a rich table format."""
        if not logs:
            console.print("[yellow]No logs found.[/yellow]")
            return

        table = Table(title=title, show_header=True, header_style="bold magenta")
        
        # Add columns
        for column in logs[0].keys():
            table.add_column(column, style="cyan")
        
        # Add rows
        for log in logs:
            table.add_row(*[str(value) for value in log.values()])
        
        console.print(table)

    def close(self) -> None:
        """Close the database connection."""
        self.conn.close()


# Example usage
if __name__ == "__main__":
    db = WeatherDatabase()
    try:
        # Example: Add a test log
        db.add_weather_log("Test City", 25.5, "Sunny")
        
        # Example: Display all logs
        logs = db.get_all_logs()
        db.display_logs(logs)
    finally:
        db.close()
