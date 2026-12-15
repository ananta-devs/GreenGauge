"""Analytics and Green Score computation."""

import json
import math
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session as DBSession

from .storage.models import TrackingSessionModel, AttributionResultModel, TaskModel


class SessionAnalytics:
    """Computes summary statistics and Green Score across all sessions."""

    @staticmethod
    def compute_summary(db: DBSession) -> Dict[str, Any]:
        sessions = db.query(TrackingSessionModel).all()
        completed = [s for s in sessions if s.status == "completed"]

        total_energy_kwh = 0.0
        total_co2e_g = 0.0
        total_duration = 0.0
        by_category: Dict[str, int] = {}
        by_engine: Dict[str, int] = {}

        for s in completed:
            attr = (
                db.query(AttributionResultModel)
                .filter(AttributionResultModel.session_id == s.id)
                .first()
            )
            if attr:
                total_energy_kwh += attr.total_attributed_energy_kwh or 0.0
                total_co2e_g += attr.total_attributed_co2e_g or 0.0

            total_duration += s.duration_seconds or 0.0

            # Task category
            task = db.query(TaskModel).filter(TaskModel.id == s.task_id).first()
            cat = task.category if task else "Unknown"
            by_category[cat] = by_category.get(cat, 0) + 1

            # Engine
            eng = s.measurement_engine or "unknown"
            by_engine[eng] = by_engine.get(eng, 0) + 1

        avg_duration = total_duration / len(completed) if completed else 0.0

        # Green Score: simple normalized efficiency metric (lower energy & CO2 = higher score)
        # Scores 0–100; baseline = 0.001 kWh/session as reference
        green_score: Optional[float] = None
        if completed:
            avg_energy = total_energy_kwh / len(completed)
            baseline_kwh = 0.001
            ratio = avg_energy / baseline_kwh if avg_energy > 0 else 0
            # Logarithmic compression: score = 100 * max(0, 1 - log10(ratio+1)/3)
            raw = max(0.0, 1.0 - math.log10(ratio + 1) / 3.0)
            green_score = round(raw * 100, 1)

        return {
            "total_sessions": len(sessions),
            "completed_sessions": len(completed),
            "total_attributed_energy_kwh": round(total_energy_kwh, 9),
            "total_attributed_co2e_g": round(total_co2e_g, 6),
            "avg_session_duration_seconds": round(avg_duration, 2),
            "sessions_by_category": by_category,
            "sessions_by_engine": by_engine,
            "green_score": green_score,
        }

    @staticmethod
    def compare_sessions(db: DBSession, session_ids: List[str]) -> Dict[str, Any]:
        entries = []
        for sid in session_ids:
            s = db.query(TrackingSessionModel).filter(TrackingSessionModel.id == sid).first()
            if not s:
                continue
            attr = (
                db.query(AttributionResultModel)
                .filter(AttributionResultModel.session_id == sid)
                .first()
            )
            task = db.query(TaskModel).filter(TaskModel.id == s.task_id).first()
            entries.append({
                "session_id": sid,
                "task_name": task.name if task else "Unknown",
                "category": task.category if task else "Unknown",
                "duration_seconds": s.duration_seconds or 0.0,
                "attributed_energy_kwh": attr.total_attributed_energy_kwh if attr else 0.0,
                "attributed_co2e_g": attr.total_attributed_co2e_g if attr else 0.0,
                "cpu_share": attr.cpu_attribution_ratio if attr else 0.0,
                "measurement_engine": s.measurement_engine or "",
                "carbon_region": attr.carbon_region if attr else "",
            })

        # Simple recommendation: flag the highest-CO2e session
        recommendation: Optional[str] = None
        if len(entries) >= 2:
            worst = max(entries, key=lambda e: e["attributed_co2e_g"])
            best = min(entries, key=lambda e: e["attributed_co2e_g"])
            if worst["attributed_co2e_g"] > 0 and worst["session_id"] != best["session_id"]:
                ratio = worst["attributed_co2e_g"] / max(best["attributed_co2e_g"], 1e-9)
                recommendation = (
                    f"Session '{worst['task_name']}' emitted {ratio:.1f}× more CO₂e than "
                    f"'{best['task_name']}'. Consider profiling and optimizing the higher-emission workload."
                )

        return {"sessions": entries, "recommendation": recommendation}

"""Comparison service for GreenGauge."""

from typing import Any, Dict, List
from sqlalchemy.orm import Session as DBSession


class ComparisonService:
    """Service for comparing tracking sessions and generating green recommendations."""

    @staticmethod
    def compare_sessions(db: DBSession, session_ids: List[str]) -> Dict[str, Any]:
        return SessionAnalytics.compare_sessions(db, session_ids)

    @staticmethod
    def get_summary(db: DBSession) -> Dict[str, Any]:
        return SessionAnalytics.compute_summary(db)
