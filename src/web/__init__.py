"""Web - FastAPI backend and static frontend."""

from .api import app
from .pipeline import run_pipeline_structured

__all__ = ["app", "run_pipeline_structured"]
