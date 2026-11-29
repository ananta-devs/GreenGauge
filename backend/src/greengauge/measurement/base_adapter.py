"""Abstract base class for measurement engine adapters."""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from pathlib import Path
from pydantic import BaseModel, Field


class RawEngineResult(BaseModel):
    engine_name: str
    session_id: str
    tracking_mode: str
    duration_seconds: float
    cpu_energy_kwh: float = 0.0
    ram_energy_kwh: float = 0.0
    gpu_energy_kwh: float = 0.0
    total_energy_kwh: float = 0.0
    co2_emissions_kg: float = 0.0
    raw_output_file: Optional[str] = None
    hardware_notes: Optional[str] = None
    provenance_details: Dict[str, Any] = Field(default_factory=dict)


class BaseMeasurementAdapter(ABC):
    """Unified interface for energy and emissions measurement libraries."""

    @property
    @abstractmethod
    def engine_name(self) -> str:
        """Name of the measurement engine."""
        pass

    @property
    @abstractmethod
    def is_running(self) -> bool:
        """Whether the measurement engine is actively recording."""
        pass

    @abstractmethod
    def start(
        self,
        session_id: str,
        tracking_mode: str = "machine",
        measure_period_sec: int = 1,
        project_name: str = "GreenGauge",
        output_dir: Optional[Path] = None,
        **kwargs: Any,
    ) -> None:
        """Starts the measurement engine."""
        pass

    @abstractmethod
    def stop(self) -> RawEngineResult:
        """Stops the measurement engine and returns standardized raw telemetry."""
        pass
