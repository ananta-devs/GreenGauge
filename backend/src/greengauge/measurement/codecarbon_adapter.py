"""CodeCarbon measurement engine adapter."""

import os
import time
import pandas as pd
from pathlib import Path
from typing import Dict, Any, Optional

from .base_adapter import BaseMeasurementAdapter, RawEngineResult
from ..config import CODECARBON_DIR

try:
    from codecarbon import EmissionsTracker, OutputMethod
except ImportError:
    EmissionsTracker = None


def safe_float(val: Any, default: float = 0.0) -> float:
    """Safely converts strings and objects to float, handling 'N/A', None, and empty strings."""
    if val is None or pd.isna(val):
        return default
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip().upper()
    if s in ("N/A", "NA", "NONE", "NULL", ""):
        return default
    try:
        return float(s)
    except (ValueError, TypeError):
        return default


class CodeCarbonAdapter(BaseMeasurementAdapter):
    """Adapter wrapping CodeCarbon EmissionsTracker with raw data preservation."""

    def __init__(self):
        self._tracker: Optional[EmissionsTracker] = None
        self._session_id: Optional[str] = None
        self._tracking_mode: str = "machine"
        self._start_time: Optional[float] = None
        self._output_file: Optional[Path] = None
        self._is_running: bool = False

    @property
    def engine_name(self) -> str:
        return "codecarbon"

    @property
    def is_running(self) -> bool:
        return self._is_running

    def start(
        self,
        session_id: str,
        tracking_mode: str = "machine",
        measure_period_sec: int = 1,
        project_name: str = "GreenGauge",
        output_dir: Optional[Path] = None,
        **kwargs: Any,
    ) -> None:
        if self._is_running:
            raise RuntimeError("CodeCarbon tracker is already running.")

        if EmissionsTracker is None:
            raise RuntimeError("CodeCarbon library is not installed.")

        self._session_id = session_id
        self._tracking_mode = tracking_mode
        self._start_time = time.time()

        target_dir = output_dir or CODECARBON_DIR
        target_dir.mkdir(parents=True, exist_ok=True)
        self._output_file = target_dir / f"codecarbon_{session_id}.csv"

        # Initialize CodeCarbon tracker
        tracker_kwargs = {
            "project_name": project_name,
            "measure_power_secs": measure_period_sec,
            "tracking_mode": tracking_mode,
            "output_file": self._output_file.name,
            "output_dir": str(self._output_file.parent),
            "log_level": "WARNING",
        }
        try:
            from codecarbon import OutputMethod
            tracker_kwargs["output_methods"] = [OutputMethod.CSV]
        except Exception:
            tracker_kwargs["save_to_file"] = True

        self._tracker = EmissionsTracker(**tracker_kwargs)
        self._tracker.start()
        self._is_running = True

    def stop(self) -> RawEngineResult:
        if not self._is_running or not self._tracker:
            raise RuntimeError("Cannot stop CodeCarbon: Tracker is not running.")

        final_emissions = None
        try:
            final_emissions = self._tracker.stop()
        except Exception as e:
            # CodeCarbon might raise if duration is extremely short
            pass

        self._is_running = False
        duration = time.time() - (self._start_time or time.time())

        # Extract metrics from final emissions or parsed output CSV
        cpu_energy = 0.0
        ram_energy = 0.0
        gpu_energy = 0.0
        total_energy = 0.0
        co2_emissions = 0.0
        details = {}

        if self._output_file and self._output_file.exists():
            try:
                df = pd.read_csv(self._output_file)
                if not df.empty:
                    last_row = df.iloc[-1]
                    cpu_energy = safe_float(last_row.get("cpu_energy", 0.0))
                    ram_energy = safe_float(last_row.get("ram_energy", 0.0))
                    gpu_energy = safe_float(last_row.get("gpu_energy", 0.0))
                    total_energy = safe_float(last_row.get("energy_consumed", 0.0))
                    co2_emissions = safe_float(last_row.get("emissions", 0.0))
                    duration = safe_float(last_row.get("duration", duration), default=duration)
                    details = {
                        "country_name": str(last_row.get("country_name", "")),
                        "country_iso_code": str(last_row.get("country_iso_code", "")),
                        "region": str(last_row.get("region", "")),
                        "cpu_model": str(last_row.get("cpu_model", "")),
                        "gpu_model": str(last_row.get("gpu_model", "")),
                        "ram_total_size": safe_float(last_row.get("ram_total_size", 0.0)),
                    }
            except Exception:
                pass

        if self._tracker:
            # Fall back to internal tracker properties if CSV was not yet flushed or empty
            if cpu_energy == 0.0 and hasattr(self._tracker, "_total_cpu_energy"):
                cpu_energy = float(getattr(self._tracker._total_cpu_energy, "kWh", 0.0))
            if ram_energy == 0.0 and hasattr(self._tracker, "_total_ram_energy"):
                ram_energy = float(getattr(self._tracker._total_ram_energy, "kWh", 0.0))
            if gpu_energy == 0.0 and hasattr(self._tracker, "_total_gpu_energy"):
                gpu_energy = float(getattr(self._tracker._total_gpu_energy, "kWh", 0.0))
            if total_energy == 0.0 and hasattr(self._tracker, "_total_energy"):
                total_energy = float(getattr(self._tracker._total_energy, "kWh", 0.0))
            if final_emissions is not None and co2_emissions == 0.0:
                co2_emissions = float(final_emissions)

        result = RawEngineResult(
            engine_name="codecarbon",
            session_id=self._session_id or "unknown",
            tracking_mode=self._tracking_mode,
            duration_seconds=round(duration, 3),
            cpu_energy_kwh=cpu_energy,
            ram_energy_kwh=ram_energy,
            gpu_energy_kwh=gpu_energy,
            total_energy_kwh=total_energy,
            co2_emissions_kg=co2_emissions,
            raw_output_file=str(self._output_file) if self._output_file else None,
            hardware_notes="CodeCarbon on Windows EMI / RAPL",
            provenance_details=details,
        )

        self._tracker = None
        return result
