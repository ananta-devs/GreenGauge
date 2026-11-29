"""Measurement engines package with mutual exclusion and unified adapters."""

from .base_adapter import BaseMeasurementAdapter, RawEngineResult
from .codecarbon_adapter import CodeCarbonAdapter
from .eco2ai_adapter import Eco2AIAdapter
from .engine_selector import EngineSelector

__all__ = [
    "BaseMeasurementAdapter",
    "RawEngineResult",
    "CodeCarbonAdapter",
    "Eco2AIAdapter",
    "EngineSelector",
]
