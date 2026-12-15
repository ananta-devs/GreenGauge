"""Active tracking session manager running measurement + process sampling in a background thread."""

from __future__ import annotations

import json
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional

from ..attribution.attribution_engine import TaskAttributionEngine
from ..attribution.provenance import AttributionSummary
from ..carbon.carbon_intensity import CarbonIntensityService
from ..measurement.base_adapter import RawEngineResult
from ..measurement.engine_selector import EngineSelector
from ..monitoring.hardware_detector import HardwareDetector, HardwareProfile
from ..processes.membership_manager import TaskMembershipManager
from ..processes.process_sampler import ProcessSampler, TaskIntervalObservation


@dataclass
class ActiveSessionState:
    session_id: str
    task_id: str
    task_name: str
    category: str
    description: Optional[str]
    measurement_engine: str
    tracking_mode: str
    carbon_region: str
    measurement_interval_sec: float
    start_time: float = field(default_factory=time.time)
    membership_manager: Optional[TaskMembershipManager] = None
    sampler: Optional[ProcessSampler] = None
    hardware_profile: Optional[HardwareProfile] = None
    latest_observation: Optional[TaskIntervalObservation] = None
    result: Optional[RawEngineResult] = None
    attribution: Optional[AttributionSummary] = None
    is_running: bool = False
    error: Optional[str] = None


# Module-level singleton state (thread-safe via lock)
_state: Optional[ActiveSessionState] = None
_lock = threading.Lock()


def get_active_state() -> Optional[ActiveSessionState]:
    with _lock:
        return _state


def start_session(
    session_id: str,
    task_id: str,
    task_name: str,
    category: str,
    description: Optional[str],
    root_pids: List[int],
    include_children: bool,
    measurement_engine: str,
    tracking_mode: str,
    carbon_region: str,
    measurement_interval_sec: float,
) -> ActiveSessionState:
    global _state
    with _lock:
        if _state is not None and _state.is_running:
            raise RuntimeError(f"Session '{_state.session_id}' is already active.")

        hw = HardwareDetector.get_hardware_profile()
        membership = TaskMembershipManager(root_pids=root_pids, include_children=include_children)
        sampler = ProcessSampler(membership_manager=membership, interval_sec=measurement_interval_sec)

        state = ActiveSessionState(
            session_id=session_id,
            task_id=task_id,
            task_name=task_name,
            category=category,
            description=description,
            measurement_engine=measurement_engine,
            tracking_mode=tracking_mode,
            carbon_region=carbon_region,
            measurement_interval_sec=measurement_interval_sec,
            membership_manager=membership,
            sampler=sampler,
            hardware_profile=hw,
            is_running=True,
        )
        _state = state

    # Start measurement engine (raises if another engine is running)
    EngineSelector.start_session(
        engine_name=measurement_engine,
        session_id=session_id,
        tracking_mode=tracking_mode,
        measure_period_sec=max(1, int(measurement_interval_sec)),
        project_name="GreenGauge",
    )

    # Start background process sampler
    sampler.start_background()

    return state


def add_root_process(pid: int, include_children: bool = True) -> None:
    with _lock:
        if _state is None or not _state.is_running:
            raise RuntimeError("No active session.")
        if _state.membership_manager:
            _state.membership_manager.add_root(pid)


def remove_process(pid: int) -> None:
    with _lock:
        if _state is None or not _state.is_running:
            raise RuntimeError("No active session.")
        if _state.membership_manager:
            _state.membership_manager.remove_process(pid)


def get_live_snapshot() -> Optional[Dict[str, Any]]:
    with _lock:
        if _state is None:
            return None
        obs = _state.latest_observation
        if _state.sampler and _state.sampler.observations:
            obs = _state.sampler.observations[-1]
        elapsed = time.time() - _state.start_time
        return {
            "session_id": _state.session_id,
            "task_id": _state.task_id,
            "task_name": _state.task_name,
            "status": "running" if _state.is_running else "completed",
            "elapsed_seconds": round(elapsed, 1),
            "active_process_count": obs.active_process_count if obs else 0,
            "total_member_count": obs.total_member_count if obs else 0,
            "task_cpu_share": obs.task_cpu_share if obs else 0.0,
            "task_rss_mb": obs.task_rss_mb if obs else 0.0,
            "latest_energy_kwh": None,  # Only available at stop
            "latest_co2e_g": None,
            "measurement_engine": _state.measurement_engine,
            "carbon_region": _state.carbon_region,
        }


def stop_session() -> Dict[str, Any]:
    """Stops the active session and returns finalized result dict."""
    global _state
    with _lock:
        if _state is None or not _state.is_running:
            raise RuntimeError("No active session to stop.")
        state = _state

    # Stop sampler (runs final tick)
    state.sampler.stop()

    # Stop measurement engine – raw telemetry
    raw_result: RawEngineResult = EngineSelector.stop_session()

    # Retrieve carbon intensity
    carbon_record = CarbonIntensityService.get_intensity(state.carbon_region)

    # Attribution
    attribution = TaskAttributionEngine.attribute(
        session_id=state.session_id,
        engine_result=raw_result,
        observations=state.sampler.observations,
        has_discrete_gpu=state.hardware_profile.has_dedicated_gpu if state.hardware_profile else False,
        carbon_intensity_g_kwh=carbon_record.intensity_g_kwh,
        carbon_region=state.carbon_region,
    )

    # Build result dictionaries for persistence
    members_data = []
    for m in state.membership_manager.members.values():
        members_data.append({
            "pid": m.pid,
            "ppid": m.ppid,
            "create_time": m.create_time,
            "name": m.name,
            "is_root": m.is_root,
            "include_descendants": True,
            "is_excluded": m.is_excluded,
            "has_exited": m.has_exited,
            "first_seen": m.first_seen,
            "exit_time": m.exit_time,
            "total_cpu_sec": round(m.total_cpu_sec, 4),
            "peak_rss_mb": round(m.peak_rss_bytes / (1024 ** 2), 2),
        })

    observations_data = [obs.model_dump() for obs in state.sampler.observations]
    raw_result_dict = raw_result.model_dump()
    attribution_dict = attribution.model_dump()
    hw_dict = state.hardware_profile.model_dump() if state.hardware_profile else {}
    carbon_dict = carbon_record.model_dump()

    with _lock:
        state.is_running = False
        state.result = raw_result
        state.attribution = attribution
        _state = None

    return {
        "session_id": state.session_id,
        "task_id": state.task_id,
        "task_name": state.task_name,
        "category": state.category,
        "description": state.description,
        "duration_seconds": raw_result.duration_seconds,
        "measurement_engine": state.measurement_engine,
        "tracking_mode": state.tracking_mode,
        "hardware_profile": hw_dict,
        "carbon_intensity": carbon_dict,
        "raw_engine_result": raw_result_dict,
        "attribution_summary": attribution_dict,
        "members": members_data,
        "observations": observations_data,
    }
