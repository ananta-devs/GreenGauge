"""Engine selection and mutual exclusion coordinator."""

import threading
from typing import Dict, Optional
from .base_adapter import BaseMeasurementAdapter, RawEngineResult
from .codecarbon_adapter import CodeCarbonAdapter
from .eco2ai_adapter import Eco2AIAdapter


class EngineSelector:
    """
    Coordinates measurement engines and enforces strict mutual exclusion.
    Only one measurement engine can be active across the host at any given time.
    """

    _lock = threading.Lock()
    _active_adapter: Optional[BaseMeasurementAdapter] = None
    _active_session_id: Optional[str] = None

    @classmethod
    def get_adapter(cls, engine_name: str) -> BaseMeasurementAdapter:
        engine_lower = engine_name.lower().strip()
        if engine_lower == "codecarbon":
            return CodeCarbonAdapter()
        elif engine_lower == "eco2ai":
            return Eco2AIAdapter()
        else:
            raise ValueError(f"Unsupported measurement engine: '{engine_name}'. Must be 'codecarbon' or 'eco2ai'.")

    @classmethod
    def start_session(
        cls,
        engine_name: str,
        session_id: str,
        tracking_mode: str = "machine",
        measure_period_sec: int = 1,
        project_name: str = "GreenGauge",
        **kwargs,
    ) -> BaseMeasurementAdapter:
        with cls._lock:
            if cls._active_adapter is not None and cls._active_adapter.is_running:
                raise RuntimeError(
                    f"Conflict: Engine '{cls._active_adapter.engine_name}' is already active for session "
                    f"'{cls._active_session_id}'. Cannot start '{engine_name}' simultaneously."
                )

            adapter = cls.get_adapter(engine_name)
            adapter.start(
                session_id=session_id,
                tracking_mode=tracking_mode,
                measure_period_sec=measure_period_sec,
                project_name=project_name,
                **kwargs,
            )
            cls._active_adapter = adapter
            cls._active_session_id = session_id
            return adapter

    @classmethod
    def stop_session(cls) -> RawEngineResult:
        with cls._lock:
            if cls._active_adapter is None or not cls._active_adapter.is_running:
                raise RuntimeError("No active measurement engine session to stop.")

            try:
                result = cls._active_adapter.stop()
                return result
            finally:
                cls._active_adapter = None
                cls._active_session_id = None

    @classmethod
    def is_engine_active(cls) -> bool:
        with cls._lock:
            return cls._active_adapter is not None and cls._active_adapter.is_running

    @classmethod
    def active_engine_name(cls) -> Optional[str]:
        with cls._lock:
            return cls._active_adapter.engine_name if cls._active_adapter else None
