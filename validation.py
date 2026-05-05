"""
validation.py handles all input validation before pipeline data reaches the data store.

I separated validation from the storage layer to follow the separation of concerns principle: 
if the validation rules change later, only this module needs editing,while the model and storage code stay untouched.

validation can be tested in isolation, without needing to use the JSON file or run the rest of the system.
"""
from datetime import datetime
from typing import Optional
from exceptions import PipelineValidationError


VALID_STATUSES = ["success", "failed", "processing"]


def validate_pipeline_run(
    pipeline_name: str,
    client_name: str,
    executed_at: str,
    runtime_seconds: float,
    status: str,
    error_message: Optional[str] = None
) -> None:
    """
    Validate every field of a new pipeline run before it is persisted.

    Raises PipelineValidationError on the first failing field (a fail-fast design)
    """

    # Name validation
    if not isinstance(pipeline_name, str) or not pipeline_name.strip():
        raise PipelineValidationError("pipeline_name must not be empty")

    if not isinstance(client_name, str) or not client_name.strip():
        raise PipelineValidationError("client_name must not be empty")

    # Runtime validation
    if not isinstance(runtime_seconds, (int, float)):
        raise PipelineValidationError("runtime_seconds must be a number")

    if runtime_seconds < 0:
        raise PipelineValidationError("runtime_seconds cannot be negative")

    # Status validation
    if status.lower() not in VALID_STATUSES:
        raise PipelineValidationError(
            f"status must be one of: {VALID_STATUSES}"
        )

    if status.lower() == "failed" and not error_message:
        raise PipelineValidationError(
            "An error message is required when the status is 'failed'."
        )

    # Datetime validation — we expect ISO 8601, e.g. '2026-04-07T00:00:00'
    try:
        datetime.fromisoformat(executed_at)
    except (ValueError, TypeError):
        raise PipelineValidationError(
            "executed_at must be a valid ISO 8601 datetime string"
        )


def normalise_status(status: str) -> str:
    """
    Strips whitespace and lowercase from the raw status input.

    Sanitisation is kept separate from the main validator so it can be reused on its own (e.g. when reading user input in main.py) and tested independently.
    """
    return status.strip().lower()
