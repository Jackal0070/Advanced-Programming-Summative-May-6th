"""
This file handles the reading and writing of the pipeline data to the JSON file. It also holds the data retrieval functions and some error handling is used to define them.
"""
import json
import os 
from typing import List 
from models import PipelineRun
from exceptions import DataStoreError, PipelineNotFoundError

FILE_PATH = os.path.join(os.path.dirname(__file__), "data", "pipeline_runs.json")

def load_runs() -> List[PipelineRun]:
    """
    This function loads all pipeline runs from the JSON file.
    It returns PipelineRun as a list that has all stored pipeline runs or an empty list if it hasn't been created yet.
    """
    
    # if the file does not exist yet, software will return an empty list
    if not os.path.exists(FILE_PATH): 
        return []
    
    try:
        with open(FILE_PATH, "r", encoding = "utf-8") as f:
            raw_data = json.load(f)

        # rebuilds each dictionary back into an object for PipelineRun
        return[PipelineRun.from_dict(record) for record in raw_data]
    
    except json.JSONDecodeError as e:
        # This is used when the file exists but contains an invalid JSON
        raise DataStoreError(
            f"The data file is corrupted: {e}" 
        
        )
    
    except (KeyError, TypeError) as e:
        raise DataStoreError(
            f"A record in the file has an unexpected data structure: {e}"

        ) # This is raised when the record is missing in a field that is expected



def save_all_runs(runs: List[PipelineRun]) -> None:

    """
    This saves the full list of pipelines to the JSON file.
    In this function we overwrite the whole file to simplify the solution. Usually a software in industry would use a database with transactions to prevent data loss.
    This is used as a workaround as it is a limitation to this software.
    """

    try:
        #makes sure that the data exists before writing
        os.makedirs(os.path.dirname(FILE_PATH), exist_ok = True)
        
        with open(FILE_PATH, "w", encoding = "utf-8") as f:
            json.dump([run.to_dict() for run in runs], f, indent = 2) #format the JSON with indent 2 to make the JSON more readable for debugging

    except OSError as e:
        raise DataStoreError(
            f"Failed to write in the file at '{FILE_PATH}' : {e}"
        )
    



#Public storage
def add_run(run:PipelineRun) -> None:

    """
    This keeps a new pipeline run to the data store.

    The argument is the run:PipelineRun which is the validated PipelineRun object. It raises a data store error if it cannot be saved.
    """

    existing_runs = load_runs()
    existing_runs.append(run)
    save_all_runs(existing_runs)


def get_runs() -> List[PipelineRun]:
    
    #Gets all pipeline runs from the data store and returns a list of PipelineRun.
    

    return load_runs()


def get_runs_pipeline_name(pipeline_name: str) -> List[PipelineRun]:
    """
    This gets all runs for a specific pipeline name.
    It uses list comprehension for concise filtering. This has been designed to not be case sensitive to improve usability.
    
    The function uses the pipeline_name as an argument that will be used to search for a pipeline.
    It then returns the matching runs sorted by execution time in list format.
    It raises the PipelineNotFoundError if no runs are available for the pipeline.
    """
    all_runs = load_runs()

    matches = [
        run for run in all_runs
        if run.pipeline_name.lower() == pipeline_name.lower() #searching using lowercase on both sides of the comparison.
    ]

    if not matches:
        raise PipelineNotFoundError(
            f"No runs found for pipeline: {pipeline_name}"
        )
    
    # This sorts the matches using the executed_at ISO string, which are sorted as plain strings so no parsing is needed
    return sorted(matches, key = lambda r: r.executed_at, reverse=True)

# Gets all pipeline runs with a status
def get_runs_status (status:str) -> List[PipelineRun]:


    all_runs = load_runs()
    return [run for run in all_runs if run.status == status.lower()]

# Gets all failed runs
def get_failed_runs() -> List[PipelineRun]:
    """
    This method is used to retrieve all failed pipeline runs.

    I have used a dedicated method for this as there is a monitoring use case. 
    It makes the code more readable than a line of code like "get_runs_by_status('failed')"
    """

    return get_runs_status("failed")

#Gets all slow runs where the runtime exceeded the threshold value
def get_slow_runs(threshold_seconds: float) ->  List[PipelineRun]:
    all_runs = load_runs()

    slow_runs = [
        run for run in all_runs
        if run.runtime_seconds > threshold_seconds
    ]

    #Sorts the slowest runs first so the most severe results appear at the top
    return sorted (slow_runs, key = lambda r: r.runtime_seconds, reverse = True)

def get_unique_pipeline() -> set:

    all_runs = load_runs()
    return{run.pipeline_name for run in all_runs}



