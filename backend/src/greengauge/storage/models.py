"""SQLAlchemy ORM models for GreenGauge – preserving raw and derived data separately."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean, Column, DateTime, Float, ForeignKey,
    Integer, String, Text, func,
)
from sqlalchemy.orm import relationship

from .database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


class TaskModel(Base):
    __tablename__ = "tasks"

    id = Column(String, primary_key=True, default=_uuid)
    name = Column(String(256), nullable=False)
    category = Column(String(64), nullable=False, default="General Computing")
    description = Column(Text, nullable=True)
    project_name = Column(String(256), nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    sessions = relationship("TrackingSessionModel", back_populates="task", cascade="all, delete-orphan")


class TrackingSessionModel(Base):
    __tablename__ = "tracking_sessions"

    id = Column(String, primary_key=True, default=_uuid)
    task_id = Column(String, ForeignKey("tasks.id"), nullable=False)
    measurement_engine = Column(String(32), nullable=False, default="codecarbon")
    tracking_mode = Column(String(32), nullable=False, default="machine")
    status = Column(String(32), nullable=False, default="pending")  # pending | running | completed | failed
    started_at = Column(DateTime, nullable=True)
    stopped_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Float, nullable=True)
    measurement_interval_sec = Column(Float, nullable=False, default=1.0)
    # JSON blobs stored as text for portability
    hardware_profile_json = Column(Text, nullable=True)
    carbon_intensity_json = Column(Text, nullable=True)

    task = relationship("TaskModel", back_populates="sessions")
    process_memberships = relationship("ProcessMembershipModel", back_populates="session", cascade="all, delete-orphan")
    process_metrics = relationship("ProcessMetricModel", back_populates="session", cascade="all, delete-orphan")
    energy_measurements = relationship("EnergyMeasurementModel", back_populates="session", cascade="all, delete-orphan")
    attribution_results = relationship("AttributionResultModel", back_populates="session", cascade="all, delete-orphan")


class ProcessMembershipModel(Base):
    __tablename__ = "process_memberships"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("tracking_sessions.id"), nullable=False)
    pid = Column(Integer, nullable=False)
    ppid = Column(Integer, nullable=False, default=0)
    create_time = Column(Float, nullable=True)
    name = Column(String(256), nullable=True)
    exe_path = Column(Text, nullable=True)
    membership_type = Column(String(32), nullable=False, default="root")  # root | descendant | added
    is_root = Column(Boolean, nullable=False, default=False)
    include_descendants = Column(Boolean, nullable=False, default=True)
    is_excluded = Column(Boolean, nullable=False, default=False)
    has_exited = Column(Boolean, nullable=False, default=False)
    start_time = Column(Float, nullable=True)
    exit_time = Column(Float, nullable=True)
    # Aggregated metrics at stop time
    total_cpu_sec = Column(Float, nullable=True, default=0.0)
    peak_rss_mb = Column(Float, nullable=True, default=0.0)

    session = relationship("TrackingSessionModel", back_populates="process_memberships")


class ProcessMetricModel(Base):
    __tablename__ = "process_metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("tracking_sessions.id"), nullable=False)
    timestamp = Column(Float, nullable=False)
    elapsed_seconds = Column(Float, nullable=False)
    task_cpu_total_sec = Column(Float, nullable=True)
    task_delta_cpu_sec = Column(Float, nullable=True)
    task_cpu_share = Column(Float, nullable=True)
    task_rss_bytes = Column(Integer, nullable=True)
    task_rss_mb = Column(Float, nullable=True)
    active_process_count = Column(Integer, nullable=True)

    session = relationship("TrackingSessionModel", back_populates="process_metrics")


class EnergyMeasurementModel(Base):
    __tablename__ = "energy_measurements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("tracking_sessions.id"), nullable=False)
    measurement_engine = Column(String(32), nullable=False)
    tracking_mode = Column(String(32), nullable=False)
    duration_seconds = Column(Float, nullable=True)
    # Raw library outputs – never overwritten after insertion
    cpu_energy_kwh = Column(Float, nullable=True)
    ram_energy_kwh = Column(Float, nullable=True)
    gpu_energy_kwh = Column(Float, nullable=True)
    total_energy_kwh = Column(Float, nullable=True)
    co2_emissions_kg = Column(Float, nullable=True)
    raw_output_file = Column(Text, nullable=True)
    hardware_notes = Column(Text, nullable=True)
    provenance_json = Column(Text, nullable=True)

    session = relationship("TrackingSessionModel", back_populates="energy_measurements")


class AttributionResultModel(Base):
    __tablename__ = "attribution_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("tracking_sessions.id"), nullable=False)
    completeness = Column(String(32), nullable=True)
    duration_seconds = Column(Float, nullable=True)
    task_cpu_time_sec = Column(Float, nullable=True)
    host_cpu_time_sec = Column(Float, nullable=True)
    cpu_attribution_ratio = Column(Float, nullable=True)
    # Attributed task totals
    task_cpu_energy_kwh = Column(Float, nullable=True)
    task_ram_energy_kwh = Column(Float, nullable=True)
    task_gpu_energy_kwh = Column(Float, nullable=True)
    total_attributed_energy_kwh = Column(Float, nullable=True)
    total_attributed_energy_joules = Column(Float, nullable=True)
    total_attributed_co2e_g = Column(Float, nullable=True)
    total_attributed_co2e_kg = Column(Float, nullable=True)
    carbon_intensity_g_kwh = Column(Float, nullable=True)
    carbon_region = Column(String(16), nullable=True)
    warnings_json = Column(Text, nullable=True)
    # Full JSON snapshot of the AttributionSummary for archival
    full_summary_json = Column(Text, nullable=True)

    session = relationship("TrackingSessionModel", back_populates="attribution_results")
