"""Session reporting service generating structured telemetry summaries."""

import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from pydantic import BaseModel

from ..attribution.provenance import AttributionSummary
from ..monitoring.hardware_detector import HardwareProfile, HardwareDetector
from ..processes.membership_manager import MemberProcessRecord
from ..measurement.base_adapter import RawEngineResult


class ProcessTelemetryReport(BaseModel):
    pid: int
    ppid: int
    name: str
    is_root: bool
    status: str
    total_cpu_sec: float
    peak_rss_mb: float


class FullSessionReport(BaseModel):
    session_id: str
    task_name: str
    category: str
    description: Optional[str] = None
    engine_name: str
    tracking_mode: str
    duration_seconds: float
    hardware_profile: HardwareProfile
    attribution: AttributionSummary
    tracked_processes: List[ProcessTelemetryReport]
    raw_engine_result: RawEngineResult


class ReportService:
    """Constructs comprehensive session telemetry reports."""

    @classmethod
    def generate_report(
        cls,
        session_id: str,
        task_name: str,
        category: str,
        description: Optional[str],
        engine_result: RawEngineResult,
        attribution_summary: AttributionSummary,
        members: Dict[Any, MemberProcessRecord],
        hardware_profile: Optional[HardwareProfile] = None,
    ) -> FullSessionReport:
        hw = hardware_profile or HardwareDetector.get_hardware_profile()

        proc_reports: List[ProcessTelemetryReport] = []
        for member in members.values():
            proc_reports.append(
                ProcessTelemetryReport(
                    pid=member.pid,
                    ppid=member.ppid,
                    name=member.name,
                    is_root=member.is_root,
                    status="exited" if member.has_exited else "running",
                    total_cpu_sec=round(member.total_cpu_sec, 4),
                    peak_rss_mb=round(member.peak_rss_bytes / (1024 ** 2), 2),
                )
            )

        return FullSessionReport(
            session_id=session_id,
            task_name=task_name,
            category=category,
            description=description,
            engine_name=engine_result.engine_name,
            tracking_mode=engine_result.tracking_mode,
            duration_seconds=engine_result.duration_seconds,
            hardware_profile=hw,
            attribution=attribution_summary,
            tracked_processes=proc_reports,
            raw_engine_result=engine_result,
        )
