"""eco2AI measurement engine adapter."""

import os
import time
import pandas as pd
from pathlib import Path
from typing import Dict, Any, Optional

from .base_adapter import BaseMeasurementAdapter, RawEngineResult
from ..config import ECO2AI_DIR

try:
    import eco2ai
except ImportError:
    eco2ai = None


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


class Eco2AIAdapter(BaseMeasurementAdapter):
    """Adapter wrapping eco2AI Tracker with raw output file preservation."""

    def __init__(self):
        self._tracker: Optional[Any] = None
        self._session_id: Optional[str] = None
        self._tracking_mode: str = "machine"
        self._start_time: Optional[float] = None
        self._output_file: Optional[Path] = None
        self._is_running: bool = False

    @property
    def engine_name(self) -> str:
        return "eco2ai"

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
        alpha_2_code: str = "IN",
        **kwargs: Any,
    ) -> None:
        if self._is_running:
            raise RuntimeError("eco2AI tracker is already running.")

        if eco2ai is None:
            raise RuntimeError("eco2AI library is not installed.")

        self._session_id = session_id
        self._tracking_mode = tracking_mode
        self._start_time = time.time()

        target_dir = output_dir or ECO2AI_DIR
        target_dir.mkdir(parents=True, exist_ok=True)
        self._output_file = target_dir / f"eco2ai_{session_id}.csv"
        if self._output_file.exists():
            try:
                self._output_file.unlink()
            except Exception:
                pass

        # Initialize eco2AI tracker
        # In eco2ai, cpu_processes="all" tracks whole machine, "current" tracks only current process
        cpu_proc_mode = "current" if tracking_mode == "process" else "all"

        # Enforce minimum measure_period of 5s to prevent APScheduler job congestion on Windows
        effective_period = max(measure_period_sec, 5)

        self._tracker = eco2ai.Tracker(
            project_name=project_name,
            experiment_description=f"session_{session_id}",
            file_name=str(self._output_file),
            measure_period=effective_period,
            alpha_2_code=alpha_2_code,
            cpu_processes=cpu_proc_mode,
            ignore_warnings=True,
        )
        self._tracker.start()
        self._is_running = True

    def stop(self) -> RawEngineResult:
        if not self._is_running or not self._tracker:
            raise RuntimeError("Cannot stop eco2AI: Tracker is not running.")

        try:
            # Shutdown scheduler non-blocking to prevent APScheduler shutdown hang
            if hasattr(self._tracker, "_scheduler") and self._tracker._scheduler.running:
                try:
                    self._tracker._scheduler.remove_all_jobs()
                except Exception:
                    pass
                try:
                    self._tracker._scheduler.shutdown(wait=False)
                except Exception:
                    pass
            self._tracker.stop()
        except Exception:
            pass

        self._is_running = False
        duration = time.time() - (self._start_time or time.time())

        # Extract metrics from output CSV
        power_kwh = 0.0
        co2_emissions_kg = 0.0
        cpu_name = ""
        gpu_name = ""
        region = ""
        details = {}

        if self._output_file and self._output_file.exists():
            try:
                df = pd.read_csv(self._output_file)
                if not df.empty:
                    last_row = df.iloc[-1]
                    power_kwh = safe_float(last_row.get("power_consumption(kWh)", 0.0))
                    co2_emissions_kg = safe_float(last_row.get("CO2_emissions(kg)", 0.0))
                    duration = safe_float(last_row.get("duration(s)", duration), default=duration)
                    cpu_name = str(last_row.get("CPU_name", ""))
                    gpu_name = str(last_row.get("GPU_name", ""))
                    region = str(last_row.get("region/country", ""))
                    details = {
                        "cpu_name": cpu_name,
                        "gpu_name": gpu_name,
                        "region_country": region,
                    }
            except Exception:
                pass

        result = RawEngineResult(
            engine_name="eco2ai",
            session_id=self._session_id or "unknown",
            tracking_mode=self._tracking_mode,
            duration_seconds=round(duration, 3),
            cpu_energy_kwh=power_kwh,  # eco2AI attributes total consumption to CPU/GPU model
            ram_energy_kwh=0.0,
            gpu_energy_kwh=0.0,
            total_energy_kwh=power_kwh,
            co2_emissions_kg=co2_emissions_kg,
            raw_output_file=str(self._output_file) if self._output_file else None,
            hardware_notes=f"eco2AI TDP Model for {cpu_name}",
            provenance_details=details,
        )

        self._tracker = None
        return result
