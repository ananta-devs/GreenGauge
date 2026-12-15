"""Task and Session repository helpers."""

import json
import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy.orm import Session

from ..models import (
    TaskModel, TrackingSessionModel, ProcessMembershipModel,
    ProcessMetricModel, EnergyMeasurementModel, AttributionResultModel,
)


# ─── Task Repository ──────────────────────────────────────────────────────────

class TaskRepository:

    @staticmethod
    def create(db: Session, name: str, category: str, description: Optional[str], project_name: Optional[str]) -> TaskModel:
        task = TaskModel(
            id=str(uuid.uuid4()),
            name=name,
            category=category,
            description=description,
            project_name=project_name,
        )
        db.add(task)
        db.commit()
        db.refresh(task)
        return task

    @staticmethod
    def get_by_id(db: Session, task_id: str) -> Optional[TaskModel]:
        return db.query(TaskModel).filter(TaskModel.id == task_id).first()

    @staticmethod
    def list_all(db: Session, skip: int = 0, limit: int = 100) -> List[TaskModel]:
        return db.query(TaskModel).order_by(TaskModel.created_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def delete(db: Session, task_id: str) -> bool:
        task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
        if not task:
            return False
        db.delete(task)
        db.commit()
        return True


# ─── Session Repository ───────────────────────────────────────────────────────

class SessionRepository:

    @staticmethod
    def create(
        db: Session,
        task_id: str,
        engine: str,
        tracking_mode: str,
        interval: float,
    ) -> TrackingSessionModel:
        sess = TrackingSessionModel(
            id=str(uuid.uuid4()),
            task_id=task_id,
            measurement_engine=engine,
            tracking_mode=tracking_mode,
            measurement_interval_sec=interval,
            status="pending",
        )
        db.add(sess)
        db.commit()
        db.refresh(sess)
        return sess

    @staticmethod
    def get_by_id(db: Session, session_id: str) -> Optional[TrackingSessionModel]:
        return db.query(TrackingSessionModel).filter(TrackingSessionModel.id == session_id).first()

    @staticmethod
    def list_all(db: Session, skip: int = 0, limit: int = 100) -> List[TrackingSessionModel]:
        return db.query(TrackingSessionModel).order_by(TrackingSessionModel.started_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def mark_running(db: Session, session_id: str) -> None:
        sess = db.query(TrackingSessionModel).filter(TrackingSessionModel.id == session_id).first()
        if sess:
            sess.status = "running"
            sess.started_at = datetime.utcnow()
            db.commit()

    @staticmethod
    def mark_completed(db: Session, session_id: str, duration: float, hardware_json: str, carbon_json: str) -> None:
        sess = db.query(TrackingSessionModel).filter(TrackingSessionModel.id == session_id).first()
        if sess:
            sess.status = "completed"
            sess.stopped_at = datetime.utcnow()
            sess.duration_seconds = duration
            sess.hardware_profile_json = hardware_json
            sess.carbon_intensity_json = carbon_json
            db.commit()

    @staticmethod
    def mark_failed(db: Session, session_id: str, reason: str) -> None:
        sess = db.query(TrackingSessionModel).filter(TrackingSessionModel.id == session_id).first()
        if sess:
            sess.status = "failed"
            sess.stopped_at = datetime.utcnow()
            sess.hardware_profile_json = json.dumps({"error": reason})
            db.commit()

    @staticmethod
    def save_process_memberships(db: Session, session_id: str, members: list) -> None:
        for m in members:
            rec = ProcessMembershipModel(
                session_id=session_id,
                pid=m["pid"],
                ppid=m["ppid"],
                create_time=m.get("create_time"),
                name=m.get("name", ""),
                is_root=m.get("is_root", False),
                include_descendants=m.get("include_descendants", True),
                is_excluded=m.get("is_excluded", False),
                has_exited=m.get("has_exited", False),
                start_time=m.get("first_seen"),
                exit_time=m.get("exit_time"),
                total_cpu_sec=m.get("total_cpu_sec", 0.0),
                peak_rss_mb=m.get("peak_rss_mb", 0.0),
                membership_type="root" if m.get("is_root") else "descendant",
            )
            db.add(rec)
        db.commit()

    @staticmethod
    def save_process_metrics(db: Session, session_id: str, observations: list) -> None:
        for obs in observations:
            rec = ProcessMetricModel(
                session_id=session_id,
                timestamp=obs.get("timestamp", 0.0),
                elapsed_seconds=obs.get("elapsed_seconds", 0.0),
                task_cpu_total_sec=obs.get("task_cpu_total_sec"),
                task_delta_cpu_sec=obs.get("task_delta_cpu_sec"),
                task_cpu_share=obs.get("task_cpu_share"),
                task_rss_bytes=obs.get("task_rss_bytes"),
                task_rss_mb=obs.get("task_rss_mb"),
                active_process_count=obs.get("active_process_count"),
            )
            db.add(rec)
        db.commit()

    @staticmethod
    def save_energy_measurement(db: Session, session_id: str, raw_result: dict) -> None:
        rec = EnergyMeasurementModel(
            session_id=session_id,
            measurement_engine=raw_result.get("engine_name", ""),
            tracking_mode=raw_result.get("tracking_mode", "machine"),
            duration_seconds=raw_result.get("duration_seconds"),
            cpu_energy_kwh=raw_result.get("cpu_energy_kwh"),
            ram_energy_kwh=raw_result.get("ram_energy_kwh"),
            gpu_energy_kwh=raw_result.get("gpu_energy_kwh"),
            total_energy_kwh=raw_result.get("total_energy_kwh"),
            co2_emissions_kg=raw_result.get("co2_emissions_kg"),
            raw_output_file=raw_result.get("raw_output_file"),
            hardware_notes=raw_result.get("hardware_notes"),
            provenance_json=json.dumps(raw_result.get("provenance_details", {})),
        )
        db.add(rec)
        db.commit()

    @staticmethod
    def save_attribution_result(db: Session, session_id: str, summary: dict) -> None:
        comps = summary.get("components", {})
        cpu_comp = comps.get("cpu", {})
        ram_comp = comps.get("ram", {})
        gpu_comp = comps.get("gpu", {})
        rec = AttributionResultModel(
            session_id=session_id,
            completeness=summary.get("completeness"),
            duration_seconds=summary.get("duration_seconds"),
            task_cpu_time_sec=summary.get("task_cpu_time_sec"),
            host_cpu_time_sec=summary.get("host_cpu_time_sec"),
            cpu_attribution_ratio=summary.get("cpu_attribution_ratio"),
            task_cpu_energy_kwh=cpu_comp.get("attributed_energy_kwh"),
            task_ram_energy_kwh=ram_comp.get("attributed_energy_kwh"),
            task_gpu_energy_kwh=gpu_comp.get("attributed_energy_kwh"),
            total_attributed_energy_kwh=summary.get("total_attributed_energy_kwh"),
            total_attributed_energy_joules=summary.get("total_attributed_energy_joules"),
            total_attributed_co2e_g=summary.get("total_attributed_co2e_g"),
            total_attributed_co2e_kg=summary.get("total_attributed_co2e_kg"),
            carbon_intensity_g_kwh=summary.get("carbon_intensity_g_kwh"),
            carbon_region=summary.get("carbon_region"),
            warnings_json=json.dumps(summary.get("warnings", [])),
            full_summary_json=json.dumps(summary),
        )
        db.add(rec)
        db.commit()

    @staticmethod
    def get_running_session(db: Session) -> Optional[TrackingSessionModel]:
        return db.query(TrackingSessionModel).filter(TrackingSessionModel.status == "running").first()
