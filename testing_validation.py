"""
These are the unit tests for the validation module

These tests follow the AAA structure (Wei et al, 2025): 

-Arrange: set up any data needed
-Act: call the function that is being tested
-Assert: verify the result

Each test covers a single feature of the application. Smaller tests are easier to debug when they fail.
I chose unit tests over integration testing for the validation file because there is no input and output.
The tests take test inputs and raise exceptions or returns 'None' data types.

The validation functions are pure which are appropriate for unit testing as it is deterministic.
"""


import unittest
from validation import validate_pipeline_run, normalise_status
from exceptions import PipelineValidationError

#Tests for the Validate pipeline run function
class TestValidatePipelineRun(unittest.TestCase):

    def setUp(self):
        """
        This is a function to provide values that work and are reused across the tests.
        It runs before every test method so each test is fresh and has no errors.
        """
        self.valid_data = {
            "pipeline_name": "bbp_finance",
            "client_name": "Pear",
            "executed_at": "2026-04-15T12:30:00",
            "runtime_seconds": 100.5,
            "status": "success",
            "error_message": None
        }

    
    def test_valid_run_no_raise(self): # A fully valid set of inputs should raise no exceptions


        try:
            validate_pipeline_run(**self.valid_data)
        except PipelineValidationError:
            self.fail ("validate_pipeline_run raise PipelineValidationError unexpectedly")


 # Tests for Pipeline name

    
    def test_empty_pipeline_name_raises_error(self): # An empty pipeline name string is not allowed

        self.valid_data["pipeline_name"] = ""
        with self.assertRaises(PipelineValidationError):
            validate_pipeline_run(**self.valid_data)


    def test_blank_space_pipeline_name_raises_error(self): # A pipeline name with only spaces should be treated as empty and therefore rejected 

        self.valid_data["pipeline_name"] = " "
        with self.assertRaises(PipelineValidationError):
            validate_pipeline_run(**self.valid_data)


#Datetime tests 

    
    def test_invalid_datetime_format_raises_error(self): # A datetime in the wrong format should raise an error

        self.valid_data["executed_at"] = "17/04/2026" # uses an example of an date that is not accepted, DD/MM/YYYY

        with self.assertRaises(PipelineValidationError):
            validate_pipeline_run(**self.valid_data)


    def test_valid_iso_datetime_passes(self): #A correctly formatted ISO 8601 datetime should pass validation

        self.valid_data["executed_at"] = "2026-04-17T00:00:00"
        try:
            validate_pipeline_run(**self.valid_data)
        except PipelineValidationError:
            self.fail("ISO datetime is valid and was incorrectly rejected")



# Status tests


    def test_invalid_status_raises_error(self): # A status that is not recognised is not accepted

        self.valid_data["status"] = "pending"
        with self.assertRaises(PipelineValidationError):
            validate_pipeline_run(**self.valid_data)

    def test_all_valid_statuses_pass(self):

        for status in ["success", "failed", "processing"]: #Loops through all  of the list statuses that are valid and should pass validation
            self.valid_data["status"] = status

            self.valid_data["error_message"] = "Connection time out" if status == "failed" else None #If the status has failed, it needs an error message and I have provided one for the test case
            
            try:
                validate_pipeline_run(**self.valid_data)
            except PipelineValidationError:
                self.fail(f"status '{status}' is valid and was incorrectly rejected")



# Test for the normalise status function
class TestNormaliseStatus(unittest.TestCase):
 
 #All case mismatches should be normalised to a lowercase to match the valid_statuses list
 
    def test_uppercase_is_lowercased(self):
        self.assertEqual(normalise_status("FAILED"), "failed") #

    def test_mixedcase_is_lowercased(self):
        self.assertEqual(normalise_status("Success"), "success")        


if __name__ == "__main__":
    unittest.main()