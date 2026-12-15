"""Pydantic request/response schemas for GreenGauge API."""

from __future__ import annotations
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


# ─── Task Schemas ─────────────────────────────────────────────────────────────

class TaskCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=256)
    category: str = Field("General Computing")
    description: Optional[str] = None
    project_name: Optional[str] = None


class TaskResponse(BaseModel):
    id: str
    name: str
    category: str
    description: Optional[str]
    project_name: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Process Schemas ──────────────────────────────────────────────────────────

class ProcessInfo(BaseModel):
    pid: int
    ppid: int
    name: str
    exe_path: Optional[str] = None
    cpu_percent: float = 0.0
    rss_mb: float = 0.0
    create_time: Optional[float] = None
    status: str = "running"


class AddProcessRequest(BaseModel):
    pid: int
    include_children: bool = True


# ─── Session Schemas ──────────────────────────────────────────────────────────

class StartSessionRequest(BaseModel):
    root_pids: List[int] = Field(..., min_length=1)
    include_children: bool = True
    measurement_engine: str = Field("codecarbon", pattern="^(codecarbon|eco2ai)$")
    tracking_mode: str = Field("machine", pattern="^(machine|process)$")
    carbon_region: str = Field("IN")
    measurement_interval_sec: float = Field(1.0, ge=0.5, le=60.0)


class LiveSessionStatus(BaseModel):
    session_id: str
    task_id: str
    task_name: str
    status: str
    elapsed_seconds: float
    active_process_count: int
    total_member_count: int
    task_cpu_share: float
    task_rss_mb: float
    latest_energy_kwh: Optional[float]
    latest_co2e_g: Optional[float]
    measurement_engine: str
    carbon_region: str


class SessionSummary(BaseModel):
    id: str
    task_id: str
    task_name: Optional[str]
    status: str
    measurement_engine: str
    tracking_mode: str
    started_at: Optional[datetime]
    stopped_at: Optional[datetime]
    duration_seconds: Optional[float]

    class Config:
        from_attributes = True


class ComponentAttributionOut(BaseModel):
    component_name: str
    epistemic_class: str
    raw_source_energy_kwh: float
    allocation_ratio: float
    attributed_energy_kwh: float
    attribution_method: str
    is_included_in_task_total: bool
    notes: Optional[str] = None


class AttributionOut(BaseModel):
    completeness: str
    duration_seconds: float
    task_cpu_time_sec: float
    host_cpu_time_sec: float
    cpu_attribution_ratio: float
    total_attributed_energy_kwh: float
    total_attributed_energy_joules: float
    total_attributed_co2e_g: float
    total_attributed_co2e_kg: float
    carbon_intensity_g_kwh: float
    carbon_region: str
    engine_name: str
    warnings: List[str]
    components: Dict[str, ComponentAttributionOut]


class ProcessReportEntry(BaseModel):
    pid: int
    ppid: int
    name: str
    is_root: bool
    status: str
    total_cpu_sec: float
    peak_rss_mb: float


class SessionReport(BaseModel):
    session_id: str
    task_id: str
    task_name: str
    category: str
    description: Optional[str]
    measurement_engine: str
    tracking_mode: str
    duration_seconds: float
    started_at: Optional[datetime]
    stopped_at: Optional[datetime]
    attribution: Optional[AttributionOut]
    tracked_processes: List[ProcessReportEntry]
    hardware: Optional[Dict[str, Any]]
    carbon_intensity_info: Optional[Dict[str, Any]]
    raw_engine: Optional[Dict[str, Any]]


# ─── Analytics Schemas ────────────────────────────────────────────────────────

class AnalyticsSummary(BaseModel):
    total_sessions: int
    completed_sessions: int
    total_attributed_energy_kwh: float
    total_attributed_co2e_g: float
    avg_session_duration_seconds: float
    sessions_by_category: Dict[str, int]
    sessions_by_engine: Dict[str, int]
    green_score: Optional[float]


class CompareRequest(BaseModel):
    session_ids: List[str] = Field(..., min_length=2, max_length=10)


class SessionCompareEntry(BaseModel):
    session_id: str
    task_name: str
    category: str
    duration_seconds: float
    attributed_energy_kwh: float
    attributed_co2e_g: float
    cpu_share: float
    measurement_engine: str
    carbon_region: str


class CompareResponse(BaseModel):
    sessions: List[SessionCompareEntry]
    recommendation: Optional[str]
