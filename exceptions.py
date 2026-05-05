"""
Custom exception classes are used across the pipeline monitoring system and are defined in this file. This file covers some of the error handling used in the application.

I defined custom exceptions rather than reusing generic ones like ValueError or KeyError. 
The benefit is that it can catch more specific errors like PipelineValidationError and respond to it, rather than ValueError in a try and except
block which could hide unrelated bugs making debugging more difficult.
"""


class PipelineValidationError(Exception):
    #Raised when a pipeline run fails input validation, e.g. a missing pipeline name.
    pass


class PipelineNotFoundError(Exception):
    #Raised when a pipeline name does not exist in the data store.#
    pass


class DataStoreError(Exception):
    #Raised when the JSON file cannot be read or written.
    pass
