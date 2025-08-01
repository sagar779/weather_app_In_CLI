from typing import List, Dict, Any
from rich.console import Console
from rich.table import Table
from datetime import datetime

console = Console()

def display_table(data: List[Dict[str, Any]], title: str = "Data") -> None:
    """Display data in a formatted table."""
    if not data:
        console.print("[yellow]No data to display.[/yellow]")
        return

    table = Table(title=title, show_header=True, header_style="bold magenta")
    
    # Add columns
    for key in data[0].keys():
        table.add_column(key, style="cyan")
    
    # Add rows
    for row in data:
        table.add_row(*[str(value) for value in row.values()])
    
    console.print(table)

def validate_date(date_str: str) -> bool:
    """Validate if the input string is a valid date in YYYY-MM-DD format."""
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return True
    except ValueError:
        return False

def export_to_csv(data: List[Dict[str, Any]], filename: str = "weather_export.csv") -> None:
    """Export data to a CSV file."""
    if not data:
        console.print("[yellow]No data to export.[/yellow]")
        return
    
    try:
        import csv
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
        console.print(f"[green]✓ Data successfully exported to {filename}[/green]")
    except Exception as e:
        console.print(f"[red]Error exporting to CSV: {str(e)}[/red]")

def get_user_confirmation(prompt: str) -> bool:
    """Get yes/no confirmation from user."""
    while True:
        response = input(f"{prompt} (y/n): ").strip().lower()
        if response in ('y', 'yes'):
            return True
        elif response in ('n', 'no'):
            return False
        console.print("Please enter 'y' or 'n'.")
