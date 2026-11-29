"""Epistemic classification and provenance metadata schemas."""

from enum import Enum
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class EpistemicClass(str, Enum):
    DIRECT_MEASUREMENT = "direct_hardware_measurement"
    LIBRARY_ESTIMATE = "library_modeled_estimate"
    ATTRIBUTED_TASK_ESTIMATE = "attributed_task_estimate"
    CONTEXT_ONLY = "system_context_only"
    UNSUPPORTED = "unsupported_or_unallocated"


class CompletenessStatus(str, Enum):
    COMPLETE = "COMPLETE"
    PARTIAL_CPU_ONLY = "PARTIAL_CPU_ONLY"
    ESTIMATED_MODEL = "ESTIMATED_MODEL"
    UNAVAILABLE = "UNAVAILABLE"


class ComponentAttribution(BaseModel):
    component_name: str  # cpu, ram, gpu
    epistemic_class: EpistemicClass
    raw_source_energy_kwh: float
    allocation_ratio: float
    attributed_energy_kwh: float
    attribution_method: str
    is_included_in_task_total: bool
    notes: Optional[str] = None


class AttributionSummary(BaseModel):
    session_id: str
    engine_name: str
    completeness: CompletenessStatus
    duration_seconds: float
    task_cpu_time_sec: float
    host_cpu_time_sec: float
    cpu_attribution_ratio: float
    components: Dict[str, ComponentAttribution]
    total_attributed_energy_kwh: float
    total_attributed_energy_joules: float
    total_attributed_co2e_g: float
    total_attributed_co2e_kg: float
    carbon_intensity_g_kwh: float
    carbon_region: str
    warnings: List[str] = Field(default_factory=list)
