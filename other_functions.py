"""
I have created a file for other functions that are used across the application.

This is because some of the functions do not belong to a specific layer in terms of validation, business logic or data access. 
I have created them here specifically to avoid duplication and improve maintability and performance.
For example I may need to format the datetime in two modules, I can import them from here instead of defining it in multiple modules.
"""

from datetime import datetime

def get_current_timestamp() -> str:
    """
    This returns the date time as an ISO 8601 string.

    I have used ISO 8601 format throughout the application because it is not ambiguous and can be sorted as a plain string.
    ISO 8601 format is recognised internationally, date formats like '12/01/2026' can vary in meaning by location i.e America and the UK
    """

    return datetime.now().strftime ("%Y-%m-%dT%H:%M:%S")


def pipeline_run_display_list(runs:list, title:str = "Pipeline Runs") -> None:
    """
    Prints a formatted list of PipelineRun objects.

    I have decided to use a function for display to centralise the logic so that is consistent everywhere it is used. 
    This means that I only need to change this function to update the display.
    """

    print(f"\n{title} ({len(runs)})")

    if not runs:
        print("No records to display")
        return 
    for run in runs:
        print(f"{run}")


def format_alerts(alert:dict) -> str:
    """
    This formats an alert dictionary into readable text in the console

    It takes in the alert dictionary argument used in monitoring.py and returns it to a formatted alert string.
    """
    alert_type = alert.get("alert_type", "System")

    message = alert.get("message", "No details available.")

    return f"[{alert_type}] {message}"





