"""
main.py handles all user interactions (input and output) and calls the storage and monitoring layer.

This a file acts as a controller for the pipeline as it:
- Accepts input
- Displays an output to the console 
- It directs work to the appropriate monitoring and storage function.

This file contains no business logic, it only coordinates other modules. 
This ensures that the file is thin and readable and allows the main logic to be reused by a future development like a web interface without modifying a lot of the code.
"""

from models import PipelineRun
from validation import validate_pipeline_run, normalise_status
from file_storage import (
    add_run,
    get_runs,
    get_runs_pipeline_name,
    get_failed_runs,
    get_slow_runs,
    get_unique_pipeline


)

from monitoring import generate_all_alerts
from other_functions import get_current_timestamp, pipeline_run_display_list, format_alerts
from exceptions import (
    PipelineValidationError,
    PipelineNotFoundError,
    DataStoreError
)


"""
This function prompts the user for a float value repeatedly until a valid number is entered.

Without this function, every numeric input would need its own try and except loop.
Instead, this function centralises this and removes duplication following of the DRY principle.
"""
def float_prompt(prompt: str) -> float:

    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print( "Please enter a valid number (e.g 100.0 or 1.5). ")



# Feature functions 
def log_pipeline_run() -> None: 
    """
    This function collects user input for a new pipeline run, it then validates and saves it.

    We choose to validate this before saving at the point of input to prevent poor quality data from entering the store.
    If invalid data is allowed it can corrupt alerts and fixing it later is more expensive than rejecting it at the start adhering to the fail fast principle.
    """

    print("\n --Log a New Pipeline--")

    pipeline_name = input (" Pipeline name : ").strip()
    client_name = input ("Client name : ").strip()

    # the current timestamp is default to reduce interruption
    default_time = get_current_timestamp()
    executed_at_input= input(
        f" Execution datetime [{default_time}]: ").strip()
    executed_at = executed_at_input if executed_at_input else default_time

    runtime_seconds = float_prompt("Runtime (seconds): ")
    status_raw = input(" Status [success/failed/processing]: ").strip()

    status = normalise_status(status_raw)

    error_message = None

    if status == "failed":
        error_message = input ("Error message:").strip()
    """
    This validates all fields before creating the object.
    If validation fails then the exception is caught and the users see a clear error message rather than a python traceback
    """
    
    try:
        validate_pipeline_run(
            pipeline_name, client_name, executed_at, runtime_seconds, status, error_message
        )
    except PipelineValidationError as e:
        print(f"\n VALIDATION FAILED: {e}")


        return
    new_run = PipelineRun(
        pipeline_name=pipeline_name,
        client_name=client_name,
        executed_at=executed_at,
        runtime_seconds=runtime_seconds,
        status=status,
        error_message=error_message
    )

    try:
        add_run(new_run)
        print(f"\n Run logged successfully. ID{new_run.run_id[:8]}")
    
    except DataStoreError as e:
        print (f"\n Could not save run: {e}")

    
def search_pipeline_name() -> None: # This retrieves and displays all runs for a pipeline name that is entered by the user
    print("\n --Search by Pipeline Name ")
    name = input( "Enter Pipeline name: ").strip()

    try:
        runs = get_runs_pipeline_name(name)
        pipeline_run_display_list(runs, title = f"Runs for '{name}'")

    except PipelineNotFoundError as e:
        print(f"\n {e}")
    except DataStoreError as e:
        print(f"\n Data error: {e}")

def view_failed_runs () -> None: # Retrieves and displays all failed pipelines 
    print("\n -- All Failed Runs ")

    try:
        runs = get_failed_runs()
        pipeline_run_display_list(runs, title = "Failed Runs")
    except DataStoreError as e:
        print(f"\n Data error: {e}")

def view_slow_runs() -> None: # This generates and displays all current alerts for all pipelines that have ran
    print("\n-- Slow Run Detection")
    threshold = float_prompt ("Enter runtime threshold (seconds): ")

    try:
        runs = get_slow_runs(threshold)
        pipeline_run_display_list(runs, title=f"Runs exceeding {threshold}s")

    except DataStoreError as e:
        print(f"Data Error: {e}")

def view_all_alerts() -> None:
    print("\n--Alert Dashboard")

    try:
        all_runs = get_runs()
    except DataStoreError as e:
        print(f"Data Error: {e}")
        return
    
    alerts = generate_all_alerts(all_runs)

    if not alerts:
        print("\n No alerts detected.")
        return 
    
    print (f"\n {len(alerts)} alert(s) detected:\n")
    for alert in alerts:
        print(format_alerts(alert))


def view_all_pipelines() -> None: #Lists all the unique pipeline names that have been stored

    try:
        names = get_unique_pipeline()
        if not names:
            print("No pipelines logged yet.")
        
        else:
            for name in sorted(names):
                print(f" {name}")

    except DataStoreError as e:
        print(f"Data Error: {e}")


# Creating the navigation menu
def display_menu() -> None:
    print("** Data Pipeline Run Monitor **")
    print("1. Log a new pipeline run")
    print("2. Search runs by pipeline name ")
    print("3. View all failed runs")
    print("4. View slow runs")
    print("5. View all Alerts")
    print("6. View all registered pipelines")
    print("0. Exit")


"""
This is a loop for the main application. It displays the menu and directs the user input to the correct feature.

I have chosen a dictionary mapping menu as it is more scalable than a long chain of conditionals. 
Adding a new menu option only requires adding one entry to the dictionary, so no additional conditional logic is needed to update it.
"""
def main() -> None:
    #Dispatch table to map users input to the correct function
    menu_choice = {
        "1": log_pipeline_run,
        "2": search_pipeline_name,
        "3": view_failed_runs,
        "4": view_slow_runs,
        "5": view_all_alerts,
        "6": view_all_pipelines
    }

    print ("\n Welcome to Data Pipeline Run Monitor")

    while True:
        display_menu()
        choice = input(" Select an option: ").strip()

        if choice == "0":
            print("\n Thank you, goodbye.")
            break

        action = menu_choice.get(choice)

        if action:
            action() # This calls the mapped function
        else:
            print(" Invalid option, please select a number from the menu")

#This ensures that main() only runs when this file is executed directly and not when it is imported by another module. This prevents main.py from running during testing.
if __name__ == "__main__":
    main()
       

        

