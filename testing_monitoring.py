
"""
Unit tests for the monitoring feature 

The tests use in-memory Pipeline objects rather than loading it from another source.

This makes the tests fast as there is no input and output. 
It also makes the testing isolated and reliable as changes to the data file do not affect the results of the test and they always work the data defined.
"""
import unittest
from datetime import datetime

from models import PipelineRun
from monitoring import (
    failed_run_check,
    check_runtime_threshold,
    generate_all_alerts
)


def make_run(
    pipeline_name="Test_Pipeline",
    client_name="name",
    executed_at=None,
    status="success",
    runtime_seconds=99.0,
    error_message=None
) -> PipelineRun:
    """
    This a function that will create a PipelineRun with appropriate default settings.

    Without this function, every test will need to specify the fields of PipelineRun which creates repetitive test code.
    It allows each test to use the fields that are required.
    """

    if executed_at is None:
        executed_at = datetime.now().isoformat(timespec="seconds")

    return PipelineRun(
        pipeline_name=pipeline_name,
        client_name=client_name,
        executed_at=executed_at,
        runtime_seconds=runtime_seconds,
        status=status,
        error_message=error_message
    )

#Tests for the failed run alert check
class TestCheckForFailedRun(unittest.TestCase):

    def test_failed_run_generates_alert(self): # A run with a 'failed' status should produce a Failed_Run alert.

        run = make_run(status="failed", error_message="Timeout after 30s")
        alert = failed_run_check(run)
        self.assertEqual(alert["alert_type"], "Failed_Run")


    def test_processing_status_no_alert(self): # A run with 'processing' status should not be flagged as failed.

        run = make_run(status="processing")
        alert = failed_run_check(run)
        self.assertEqual(alert, {})


    def test_successful_run_no_alert(self): # A run with 'success' status should output an empty dictionary signifying no alerts.

        run = make_run(status="success")
        alert = failed_run_check(run)
        self.assertEqual(alert, {})


# Test for the runtime threshold breach alert
class TestCheckRuntimeThreshold(unittest.TestCase):

    def test_run_exceeds_threshold_alert(self): #A run that takes longer than expected should generate a Runtime_Breach alert.

        run = make_run(runtime_seconds=600.0)
        alert = check_runtime_threshold(run, threshold_seconds=300.0)
        self.assertEqual(alert["alert_type"], "Runtime_Breach")


    def test_run_within_threshold_no_alerts(self): # A run within the threshold should not generate an alert

        run = make_run(runtime_seconds=99.0)
        alert = check_runtime_threshold(run, threshold_seconds=300.0)
        self.assertEqual(alert, {})


    def test_run_at_threshold_limit_no_alerts(self): # A run that is at the threshold should not generate an alert

        run = make_run(runtime_seconds=300)
        alert = check_runtime_threshold(run, threshold_seconds=300.0)
        self.assertEqual(alert, {})


# Tests the full alert generation pipeline
class TestGenerateAllAlerts(unittest.TestCase):

    def test_no_alerts_clean_runs(self):
        
        #A fast and successful run should not produce an alert
        runs = [make_run(status="success", runtime_seconds=50.0) for i in range(5)] 
        alerts = generate_all_alerts(runs, runtime_threshold=300.0)
        self.assertEqual(alerts, [])

    # A mixed set of runs should generate multiple and different alert types
    def test_multiple_alerts(self):

        runs = [
            make_run(status="failed", error_message="Timed out after 30s"),
            make_run(status="success", runtime_seconds=500.0),
        ]
        alerts = generate_all_alerts(runs, runtime_threshold=300.0)
        alert_types = {a["alert_type"] for a in alerts}
        self.assertIn("Failed_Run", alert_types)
        self.assertIn("Runtime_Breach", alert_types)


if __name__ == "__main__":
    unittest.main()
