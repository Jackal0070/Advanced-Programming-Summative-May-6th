"""
monitoring.py contains the business logic for detecting alerts during a Pipeline run.

We have a separate service layer that its between the data storage and the main output (main.py).
We have to consider the business logic in this context: for multiple possible pipeline runs, which alerts should be raised.
The main purpose of this section is to analyse and return structured outputs.

The separation is beneficial as it means the alert logic can be tested with in-memory data without needing to touch the file system.
"""

from typing import List, Dict, Any
from datetime import datetime, timedelta

from models import PipelineRun
# Alert Thresholds

#This code below is defined as module constants so they are easy to find and alter
"""
Originally these constants were lowercase, I changed it to upper case to ensure it is clear and readable
"""
DEFAULT_RUNTIME_THRESHOLD_SECONDS = 300 # 5 minutes

DEFAULT_REPEAT_FAILURE_WINDOW_HOURS = 24 # window or repeat failure detection

DEFAULT_REPEAT_FAILURE_COUNTER = 2 # number of failures that triggers an alert

def failed_run_check(run: PipelineRun) -> Dict[str, Any]:
    """
    Checks whether a pipeline has a failed status.

    Once it verifies a failed status it returns an alert dictionary rather than a string.
    This means that other developers would be able route it to a notification system in a more developed version as part of continuous improvement
    """

    if run.status == "failed":
        return{
            "alert_type": "Failed_Run",
            "pipeline_name": run.pipeline_name,
            "client_name": run.client_name,
            "run_id": run.run_id,
            "executed_at": run.executed_at,
            "message": (
                f"Pipeline '{run.pipeline_name}' failed at {run.executed_at}. "
                f"{run.error_message}"
            )


        }
    # returns an empty dictionary to show that there is no alert
    return  {}

def check_runtime_threshold(
        run: PipelineRun,
        threshold_seconds: float = DEFAULT_RUNTIME_THRESHOLD_SECONDS

) -> Dict[str, Any]:
    """
    This function checks whether a pipeline run exceeded the runtime threshold by taking 'threshold_seconds' and run' as an argument and returns a dictionary with the alert details
    """
    
    if run.runtime_seconds > threshold_seconds:
        return {
            "alert_type": "Runtime_Breach",
            "pipeline_name" : run.pipeline_name,
            "client_name": run.client_name,
            "run_id": run.run_id,
            "runtime_seconds": run.runtime_seconds,
            "threshold_seconds": threshold_seconds,
            "message": (
                f"Pipeline '{run.pipeline_name}' exceeded runtime threshold: "
                f"{run.runtime_seconds}s (limit: {threshold_seconds}s )."

            )
        }
    return{}

def repeated_failures_check(
        pipeline_name: str,
        all_runs: List[PipelineRun],
        window_hour: int = DEFAULT_REPEAT_FAILURE_WINDOW_HOURS,
        failure_threshold : int = DEFAULT_REPEAT_FAILURE_COUNTER
) -> Dict[str, Any]:
    
    """
    This detects whether a pipeline has failed repeatedly within a time frame.

    Rather than checking a single run it analyses the run list and counts failures within a window. This feature is common in site reliability engineering for 
    detecting unstable services rather than individual failures.

    The  Default_Repeat_Failure_Window_Hours is a rolling window that catches failures regardless of what time in the day the run starts, as opposed to a fixed daily count as you can miss
    some failures that occur at midnight.
    """
    
    # This calculates the earliest point the rolling window
    now = datetime.now()
    window_start = now - timedelta(hours=window_hour)

    #This is a filter to only the failed pipeline runs that we need within the time frame
    recent_failures = [
        run for run in all_runs
        if run.pipeline_name.lower() == pipeline_name.lower()
        and run.status == "failed"
        and datetime.fromisoformat(run.executed_at) >= window_start
    
    ]

    if len(recent_failures) >= failure_threshold:
        return{
            "alert_type": "Repeated_Fails",
            "pipeline_name": pipeline_name,
            "failure_count": len(recent_failures),
            "window_hour": window_hour,
            "message": (
                f"ALERT: Pipeline '{pipeline_name}' has failed"
                f"{len(recent_failures)} times in the last {window_hour} hours")


        }
    return {}

def generate_all_alerts(
    all_runs: List[PipelineRun],
    runtime_threshold: float = DEFAULT_RUNTIME_THRESHOLD_SECONDS
) -> List[Dict[str, Any]]:
    
    """
    This checks all alert checks across all pipeline runs and returns a list.

    This is a method called by main.py. It iterates through every run and does an alert check and collects all results into an alert list. 
    I have included runtime_threshold as an argument to detect a run that has gone over the threshold time.
    """
    alerts = [] # Using a list to keep the order of alerts that appear

    """
    This section of the code tracks the pipelines we have checked for repeated failures to avoid generating the same alert multiple times.

    I have specifically used a set here for look ups and deduplication to reduce memory costs.
    """
    checked_pipelines: set = set()

    for run in all_runs:

        #This check looks for failed runs
        failed_alert = failed_run_check(run)
        if failed_alert:
            alerts.append(failed_alert)

        # The second check is to see whether the run has exceeded the runtime threshold
        runtime_alert = check_runtime_threshold(run, runtime_threshold)

        if runtime_alert:
            alerts.append(runtime_alert)

        # The last check looks for repeated fails
        if run.pipeline_name not in checked_pipelines:
            repeat_alert = repeated_failures_check(run.pipeline_name, all_runs)

            if repeat_alert:
                alerts.append(repeat_alert)

            checked_pipelines.add(run.pipeline_name)

    return alerts
    



    


