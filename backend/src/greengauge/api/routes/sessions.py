"""FastAPI route: tracking sessions lifecycle."""

from __future__ import annotations
import json
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from ...storage.database import get_db
from ...storage.models import TrackingSessionModel, AttributionResultModel, ProcessMembershipModel, TaskModel
from ...storage.repositories.session_repo import SessionRepository
from ...tasks import session_manager
from ...api.schemas.schemas import (
    StartSessionRequest, LiveSessionStatus, SessionSummary,
    SessionReport, AttributionOut, ComponentAttributionOut, ProcessReportEntry,
    AddProcessRequest,
)

router = APIRouter(tags=["sessions"])


# ─── Start session ────────────────────────────────────────────────────────────

@router.post("/tasks/{task_id}/sessions/start", status_code=201)
def start_tracking(task_id: str, payload: StartSessionRequest, db: Session = Depends(get_db)):
    # Validate task exists
    task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")

    # Check no other session is running
    running = SessionRepository.get_running_session(db)
    if running:
        raise HTTPException(
            status_code=409,
            detail=f"Session '{running.id}' is already running. Stop it before starting a new one."
        )

    # Validate at least one PID is alive
    import psutil
    alive_pids = []
    for pid in payload.root_pids:
        try:
            if psutil.pid_exists(pid):
                alive_pids.append(pid)
        except Exception:
            pass
    if not alive_pids:
        raise HTTPException(status_code=422, detail="None of the specified PIDs are alive.")

    # Create DB record
    db_session = SessionRepository.create(
        db=db,
        task_id=task_id,
        engine=payload.measurement_engine,
        tracking_mode=payload.tracking_mode,
        interval=payload.measurement_interval_sec,
    )
    SessionRepository.mark_running(db, db_session.id)

    # Start the in-memory session manager (background thread)
    try:
        session_manager.start_session(
            session_id=db_session.id,
            task_id=task_id,
            task_name=task.name,
            category=task.category,
            description=task.description,
            root_pids=alive_pids,
            include_children=payload.include_children,
            measurement_engine=payload.measurement_engine,
            tracking_mode=payload.tracking_mode,
            carbon_region=payload.carbon_region,
            measurement_interval_sec=payload.measurement_interval_sec,
        )
    except Exception as e:
        SessionRepository.mark_failed(db, db_session.id, str(e))
        raise HTTPException(status_code=500, detail=str(e))

    return {"session_id": db_session.id, "task_id": task_id, "status": "running"}


# ─── Current session ──────────────────────────────────────────────────────────

@router.get("/sessions/current")
def get_current_session():
    snap = session_manager.get_live_snapshot()
    if not snap:
        return {"status": "idle", "session_id": None}
    return snap


# ─── Live telemetry ───────────────────────────────────────────────────────────

@router.get("/sessions/{session_id}/live")
def get_live(session_id: str):
    snap = session_manager.get_live_snapshot()
    if not snap or snap["session_id"] != session_id:
        # Return last known status from DB without live data
        return {"session_id": session_id, "status": "not_active", "elapsed_seconds": 0}
    return snap


# ─── List sessions ────────────────────────────────────────────────────────────

@router.get("/sessions", response_model=List[SessionSummary])
def list_sessions(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    sessions = SessionRepository.list_all(db, skip=skip, limit=limit)
    result = []
    for s in sessions:
        task = db.query(TaskModel).filter(TaskModel.id == s.task_id).first()
        result.append(SessionSummary(
            id=s.id,
            task_id=s.task_id,
            task_name=task.name if task else None,
            status=s.status,
            measurement_engine=s.measurement_engine,
            tracking_mode=s.tracking_mode,
            started_at=s.started_at,
            stopped_at=s.stopped_at,
            duration_seconds=s.duration_seconds,
        ))
    return result


# ─── Get single session ───────────────────────────────────────────────────────

@router.get("/sessions/{session_id}", response_model=SessionSummary)
def get_session(session_id: str, db: Session = Depends(get_db)):
    s = SessionRepository.get_by_id(db, session_id)
    if not s:
        raise HTTPException(status_code=404, detail="Session not found.")
    task = db.query(TaskModel).filter(TaskModel.id == s.task_id).first()
    return SessionSummary(
        id=s.id,
        task_id=s.task_id,
        task_name=task.name if task else None,
        status=s.status,
        measurement_engine=s.measurement_engine,
        tracking_mode=s.tracking_mode,
        started_at=s.started_at,
        stopped_at=s.stopped_at,
        duration_seconds=s.duration_seconds,
    )


# ─── Add process to active session ───────────────────────────────────────────

@router.post("/sessions/{session_id}/processes", status_code=200)
def add_process(session_id: str, payload: AddProcessRequest):
    snap = session_manager.get_live_snapshot()
    if not snap or snap.get("session_id") != session_id:
        raise HTTPException(status_code=404, detail="Session not active.")
    try:
        session_manager.add_root_process(payload.pid, payload.include_children)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))
    return {"status": "added", "pid": payload.pid}


# ─── Remove process from active session ──────────────────────────────────────

@router.delete("/sessions/{session_id}/processes/{pid}", status_code=200)
def remove_process(session_id: str, pid: int):
    snap = session_manager.get_live_snapshot()
    if not snap or snap.get("session_id") != session_id:
        raise HTTPException(status_code=404, detail="Session not active.")
    try:
        session_manager.remove_process(pid)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))
    return {"status": "removed", "pid": pid}


# ─── Stop session ─────────────────────────────────────────────────────────────

@router.post("/sessions/{session_id}/stop")
def stop_tracking(session_id: str, db: Session = Depends(get_db)):
    snap = session_manager.get_live_snapshot()
    if not snap or snap.get("session_id") != session_id:
        raise HTTPException(status_code=404, detail="Session is not running.")

    try:
        result = session_manager.stop_session()
    except Exception as e:
        SessionRepository.mark_failed(db, session_id, str(e))
        raise HTTPException(status_code=500, detail=str(e))

    # Persist to database
    SessionRepository.mark_completed(
        db,
        session_id,
        duration=result["duration_seconds"],
        hardware_json=json.dumps(result["hardware_profile"]),
        carbon_json=json.dumps(result["carbon_intensity"]),
    )
    SessionRepository.save_process_memberships(db, session_id, result["members"])
    SessionRepository.save_process_metrics(db, session_id, result["observations"])
    SessionRepository.save_energy_measurement(db, session_id, result["raw_engine_result"])
    SessionRepository.save_attribution_result(db, session_id, result["attribution_summary"])

    return {"session_id": session_id, "status": "completed", "duration_seconds": result["duration_seconds"]}


# ─── Session report ───────────────────────────────────────────────────────────

@router.get("/sessions/{session_id}/report", response_model=SessionReport)
def get_report(session_id: str, db: Session = Depends(get_db)):
    s = SessionRepository.get_by_id(db, session_id)
    if not s:
        raise HTTPException(status_code=404, detail="Session not found.")

    task = db.query(TaskModel).filter(TaskModel.id == s.task_id).first()
    attr_row = db.query(AttributionResultModel).filter(AttributionResultModel.session_id == session_id).first()
    members_rows = db.query(ProcessMembershipModel).filter(ProcessMembershipModel.session_id == session_id).all()

    attribution_out: Optional[AttributionOut] = None
    if attr_row and attr_row.full_summary_json:
        summary_dict = json.loads(attr_row.full_summary_json)
        comps = {}
        for k, v in summary_dict.get("components", {}).items():
            comps[k] = ComponentAttributionOut(**v)
        attribution_out = AttributionOut(
            completeness=summary_dict.get("completeness", "UNAVAILABLE"),
            duration_seconds=summary_dict.get("duration_seconds", 0.0),
            task_cpu_time_sec=summary_dict.get("task_cpu_time_sec", 0.0),
            host_cpu_time_sec=summary_dict.get("host_cpu_time_sec", 0.0),
            cpu_attribution_ratio=summary_dict.get("cpu_attribution_ratio", 0.0),
            total_attributed_energy_kwh=summary_dict.get("total_attributed_energy_kwh", 0.0),
            total_attributed_energy_joules=summary_dict.get("total_attributed_energy_joules", 0.0),
            total_attributed_co2e_g=summary_dict.get("total_attributed_co2e_g", 0.0),
            total_attributed_co2e_kg=summary_dict.get("total_attributed_co2e_kg", 0.0),
            carbon_intensity_g_kwh=summary_dict.get("carbon_intensity_g_kwh", 0.0),
            carbon_region=summary_dict.get("carbon_region", ""),
            engine_name=summary_dict.get("engine_name", ""),
            warnings=summary_dict.get("warnings", []),
            components=comps,
        )

    processes_out = [
        ProcessReportEntry(
            pid=m.pid, ppid=m.ppid, name=m.name or "", is_root=m.is_root,
            status="exited" if m.has_exited else "tracked",
            total_cpu_sec=m.total_cpu_sec or 0.0,
            peak_rss_mb=m.peak_rss_mb or 0.0,
        )
        for m in members_rows
    ]

    hw = json.loads(s.hardware_profile_json) if s.hardware_profile_json else None
    carbon = json.loads(s.carbon_intensity_json) if s.carbon_intensity_json else None

    # Raw engine result from energy measurements
    from ...storage.models import EnergyMeasurementModel
    eng_row = db.query(EnergyMeasurementModel).filter(EnergyMeasurementModel.session_id == session_id).first()
    raw_eng = None
    if eng_row:
        raw_eng = {
            "engine_name": eng_row.measurement_engine,
            "tracking_mode": eng_row.tracking_mode,
            "duration_seconds": eng_row.duration_seconds,
            "cpu_energy_kwh": eng_row.cpu_energy_kwh,
            "ram_energy_kwh": eng_row.ram_energy_kwh,
            "gpu_energy_kwh": eng_row.gpu_energy_kwh,
            "total_energy_kwh": eng_row.total_energy_kwh,
            "co2_emissions_kg": eng_row.co2_emissions_kg,
            "hardware_notes": eng_row.hardware_notes,
        }

    return SessionReport(
        session_id=session_id,
        task_id=s.task_id,
        task_name=task.name if task else "Unknown",
        category=task.category if task else "Unknown",
        description=task.description if task else None,
        measurement_engine=s.measurement_engine,
        tracking_mode=s.tracking_mode,
        duration_seconds=s.duration_seconds or 0.0,
        started_at=s.started_at,
        stopped_at=s.stopped_at,
        attribution=attribution_out,
        tracked_processes=processes_out,
        hardware=hw,
        carbon_intensity_info=carbon,
        raw_engine=raw_eng,
    )


# ─── Export ───────────────────────────────────────────────────────────────────

@router.get("/sessions/{session_id}/export")
def export_session(session_id: str, format: str = "json", db: Session = Depends(get_db)):
    report = get_report(session_id=session_id, db=db)
    report_dict = report.model_dump(mode="json")

    if format == "csv":
        import io, csv
        buf = io.StringIO()
        writer = csv.writer(buf)
        # Flatten top-level fields
        flat = {
            "session_id": report_dict["session_id"],
            "task_name": report_dict["task_name"],
            "category": report_dict["category"],
            "duration_seconds": report_dict["duration_seconds"],
            "measurement_engine": report_dict["measurement_engine"],
        }
        if report_dict.get("attribution"):
            attr = report_dict["attribution"]
            flat.update({
                "total_attributed_energy_kwh": attr["total_attributed_energy_kwh"],
                "total_attributed_energy_joules": attr["total_attributed_energy_joules"],
                "total_attributed_co2e_g": attr["total_attributed_co2e_g"],
                "carbon_intensity_g_kwh": attr["carbon_intensity_g_kwh"],
                "carbon_region": attr["carbon_region"],
                "completeness": attr["completeness"],
            })
        writer.writerow(flat.keys())
        writer.writerow(flat.values())
        from fastapi.responses import Response
        return Response(content=buf.getvalue(), media_type="text/csv",
                        headers={"Content-Disposition": f"attachment; filename=session_{session_id}.csv"})

    elif format == "markdown":
        attr = report_dict.get("attribution") or {}
        md = f"""# GreenGauge Session Report

## Task
- **Name:** {report_dict['task_name']}
- **Category:** {report_dict['category']}
- **Engine:** {report_dict['measurement_engine']}
- **Duration:** {report_dict['duration_seconds']:.2f} s

## Energy & Carbon Attribution
- **Total Attributed Energy:** {attr.get('total_attributed_energy_kwh', 'N/A')} kWh
- **Total Attributed CO₂e:** {attr.get('total_attributed_co2e_g', 'N/A')} g
- **Carbon Intensity:** {attr.get('carbon_intensity_g_kwh', 'N/A')} gCO₂e/kWh
- **Region:** {attr.get('carbon_region', 'N/A')}
- **Completeness:** {attr.get('completeness', 'N/A')}

## Warnings
{chr(10).join('- ' + w for w in attr.get('warnings', [])) or 'None'}

## Tracked Processes
| PID | Name | Root | CPU sec | Peak RSS MB | Status |
|-----|------|------|---------|-------------|--------|
{chr(10).join(f"| {p['pid']} | {p['name']} | {'✓' if p['is_root'] else ''} | {p['total_cpu_sec']:.3f} | {p['peak_rss_mb']:.1f} | {p['status']} |" for p in report_dict.get('tracked_processes', []))}
"""
        from fastapi.responses import Response
        return Response(content=md, media_type="text/markdown",
                        headers={"Content-Disposition": f"attachment; filename=session_{session_id}.md"})

    # Default: JSON
    return JSONResponse(content=report_dict)
