"""Comparison service for GreenGauge."""

from __future__ import annotations
from typing import Any, Dict, List
from sqlalchemy.orm import Session as DBSession
from .session_analytics import SessionAnalytics


class ComparisonService:
    """Service for comparing tracking sessions and generating green recommendations."""

    @staticmethod
    def compare_sessions(db: DBSession, session_ids: List[str]) -> Dict[str, Any]:
        return SessionAnalytics.compare_sessions(db, session_ids)

    @staticmethod
    def get_summary(db: DBSession) -> Dict[str, Any]:
        return SessionAnalytics.compute_summary(db)
