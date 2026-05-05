"""
models.py defines the data models used in the Pipeline Run system.

I used the @dataclass decorator because it is reusable


I picked a dataclass over a plain dictionary like pipeline_name": "invoices_etl" because a dictionary gives no type information and accepts any key, which lets bugs slip through. 
A dataclass keeps the structure clear as it raise an error if a required field is missing making the code easier to maintain as it grows.
"""
from dataclasses import dataclass, field
from typing import Optional
import uuid


@dataclass
class PipelineRun:
    """
    Represents a single execution of a data pipeline

    fields outlined:
        pipeline_name:the name of the pipeline that was run
        client_name:the client responsible for the pipeline
        executed_at:ISO 8601 datetime string of when the run started
        runtime_seconds:how long the pipeline took to complete in seconds
        status:the outcome of the run 
        error_message:description of what went wrong on a failed run
        run_id:unique identifier that is generated using uuid4
    """
    pipeline_name:str
    client_name:str
    executed_at:str
    runtime_seconds:float
    status:str
    error_message:Optional[str] = None
    run_id:str =field(default_factory=lambda: str(uuid.uuid4()))


    def to_dict(self) -> dict:
        """
        Converts the PipelineRun into dictionary for JSON serialisation.

        This is needed because Python's json module cannot serialise a dataclass directly, as it only handles built in data types like str and int.
        """
        return {
            "run_id": self.run_id,
            "pipeline_name": self.pipeline_name,
            "client_name": self.client_name,
            "executed_at": self.executed_at,
            "runtime_seconds": self.runtime_seconds,
            "status": self.status,
            "error_message": self.error_message,
        }


    @staticmethod
    def from_dict(data:dict) -> "PipelineRun":
        """
        Rebuilds a PipelineRun object from a dictionary loaded from JSON.

        I used a staticmethod in this module so the deserialisation logic doesn't need an existing instance to call it on. 
        This keeps the conversion inside the class keeps responsibility in one place.
        """
        return PipelineRun(
            run_id=data["run_id"],
            pipeline_name=data["pipeline_name"],
            client_name=data["client_name"],
            executed_at=data["executed_at"],
            runtime_seconds=data["runtime_seconds"],
            status=data["status"],
            error_message=data.get("error_message")  # .get() returns None if the key is missing
        )
