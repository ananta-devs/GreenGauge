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

"""CPU energy attribution allocator."""

from typing import Tuple


class CPUAllocator:
    """Allocates host CPU energy to a task based on active CPU time proportion."""

    @classmethod
    def allocate(
        cls,
        task_cpu_sec: float,
        host_cpu_sec: float,
        host_cpu_energy_kwh: float,
        engine_name: str,
    ) -> ComponentAttribution:
        """
        Calculates alpha_cpu = delta_tau_task / delta_tau_host
        and computes task_cpu_energy = alpha_cpu * host_cpu_energy.
        """
        if host_cpu_sec <= 0.0 or task_cpu_sec <= 0.0:
            ratio = 0.0
        else:
            # Clamp ratio to [0.0, 1.0] to prevent race-condition anomalies
            ratio = min(1.0, max(0.0, task_cpu_sec / host_cpu_sec))

        attributed_kwh = ratio * host_cpu_energy_kwh

        method = (
            f"Proportional CPU active time share: {task_cpu_sec:.2f}s task / {host_cpu_sec:.2f}s host"
        )
        if host_cpu_energy_kwh > 0.0:
            epistemic = EpistemicClass.ATTRIBUTED_TASK_ESTIMATE
            is_included = True
            notes = f"Attributed using {engine_name} host energy reading."
        else:
            epistemic = EpistemicClass.UNSUPPORTED
            is_included = False
            notes = f"No valid host CPU energy reported by {engine_name}; CPU energy marked unsupported."

        return ComponentAttribution(
            component_name="cpu",
            epistemic_class=epistemic,
            raw_source_energy_kwh=host_cpu_energy_kwh,
            allocation_ratio=round(ratio, 6),
            attributed_energy_kwh=round(attributed_kwh, 9),
            attribution_method=method,
            is_included_in_task_total=is_included,
            notes=notes,
        )

"""RAM energy attribution allocator."""



class RAMAllocator:
    """Allocates host RAM energy based on memory footprint proportion."""

    @classmethod
    def allocate(
        cls,
        task_mean_rss_bytes: int,
        host_total_ram_bytes: int,
        host_ram_energy_kwh: float,
        engine_name: str,
    ) -> ComponentAttribution:
        """
        Calculates alpha_ram = mean(task_rss) / total_host_ram
        and computes task_ram_energy = alpha_ram * host_ram_energy.
        """
        if host_total_ram_bytes <= 0 or task_mean_rss_bytes <= 0 or host_ram_energy_kwh <= 0.0:
            ratio = 0.0
            attributed_kwh = 0.0
            is_included = False
            epistemic = EpistemicClass.UNSUPPORTED
            notes = "No valid host RAM energy reported; RAM energy marked non-attributable."
        else:
            ratio = min(1.0, max(0.0, task_mean_rss_bytes / host_total_ram_bytes))
            attributed_kwh = ratio * host_ram_energy_kwh
            is_included = True
            epistemic = EpistemicClass.ATTRIBUTED_TASK_ESTIMATE
            notes = f"Proportional allocation of {engine_name} empirical RAM model."

        method = (
            f"Memory capacity share: {task_mean_rss_bytes / (1024**2):.1f} MB / "
            f"{host_total_ram_bytes / (1024**2):.1f} MB"
        )

        return ComponentAttribution(
            component_name="ram",
            epistemic_class=epistemic,
            raw_source_energy_kwh=host_ram_energy_kwh,
            allocation_ratio=round(ratio, 6),
            attributed_energy_kwh=round(attributed_kwh, 9),
            attribution_method=method,
            is_included_in_task_total=is_included,
            notes=notes,
        )

"""GPU energy attribution allocator with strict guardrails against false attribution."""



class GPUAllocator:
    """Handles GPU energy attribution, guarding against unallocated whole-device addition."""

    @classmethod
    def allocate(
        cls,
        has_discrete_gpu: bool,
        host_gpu_energy_kwh: float,
        task_gpu_utilization: float = 0.0,
    ) -> ComponentAttribution:
        """
        Allocates GPU power if discrete per-process metrics are available.
        Otherwise reports device energy as contextual information only.
        """
        if not has_discrete_gpu:
            return ComponentAttribution(
                component_name="gpu",
                epistemic_class=EpistemicClass.UNSUPPORTED,
                raw_source_energy_kwh=0.0,
                allocation_ratio=0.0,
                attributed_energy_kwh=0.0,
                attribution_method="Integrated graphics; power subsumed in CPU package",
                is_included_in_task_total=False,
                notes="Host uses integrated GPU without standalone energy telemetry.",
            )

        if host_gpu_energy_kwh > 0.0 and task_gpu_utilization > 0.0:
            # Attributable discrete GPU share
            ratio = min(1.0, max(0.0, task_gpu_utilization / 100.0))
            attributed_kwh = ratio * host_gpu_energy_kwh
            return ComponentAttribution(
                component_name="gpu",
                epistemic_class=EpistemicClass.ATTRIBUTED_TASK_ESTIMATE,
                raw_source_energy_kwh=host_gpu_energy_kwh,
                allocation_ratio=round(ratio, 6),
                attributed_energy_kwh=round(attributed_kwh, 9),
                attribution_method=f"Discrete GPU proportional utilization: {task_gpu_utilization:.1f}%",
                is_included_in_task_total=True,
                notes="Attributed via NVML device and process utilization.",
            )

        # Discrete GPU present, but no per-process attribution available
        return ComponentAttribution(
            component_name="gpu",
            epistemic_class=EpistemicClass.CONTEXT_ONLY,
            raw_source_energy_kwh=host_gpu_energy_kwh,
            allocation_ratio=0.0,
            attributed_energy_kwh=0.0,
            attribution_method="Device-level telemetry only; per-process share unallocated",
            is_included_in_task_total=False,
            notes="Device GPU energy shown for host context only; not added to task total.",
        )

"""Task Attribution Engine synthesizing host measurements into task-specific environmental metrics."""

from typing import Dict, List, Optional
import psutil

from .measurement.base_adapter import RawEngineResult
from .processes.process_sampler import TaskIntervalObservation


class TaskAttributionEngine:
    """
    Synthesizes host energy measurements and process-tree observations
    into an academically defensible, task-attributed energy and emissions profile.
    """

    @classmethod
    def attribute(
        cls,
        session_id: str,
        engine_result: RawEngineResult,
        observations: List[TaskIntervalObservation],
        has_discrete_gpu: bool = False,
        carbon_intensity_g_kwh: float = 708.2,
        carbon_region: str = "IN",
    ) -> AttributionSummary:
        warnings: List[str] = []

        # 1. Aggregate process-tree observations
        total_task_cpu_sec = 0.0
        total_host_cpu_sec = 0.0
        rss_samples: List[int] = []

        for obs in observations:
            total_task_cpu_sec += obs.task_delta_cpu_sec
            total_host_cpu_sec += obs.host_delta_cpu_sec
            if obs.task_rss_bytes > 0:
                rss_samples.append(obs.task_rss_bytes)

        mean_task_rss = int(sum(rss_samples) / len(rss_samples)) if rss_samples else 0
        total_host_ram = psutil.virtual_memory().total

        # Guard against tick-level delta truncation or rounding drift:
        # If observations are available, ensure total_task_cpu_sec is at least the final cumulative observation
        if observations:
            last_obs = observations[-1]
            total_task_cpu_sec = max(total_task_cpu_sec, last_obs.task_cpu_total_sec)

        # If host CPU delta was zero/sparse but duration > 0, estimate host CPU seconds from duration & cores
        if total_host_cpu_sec <= 0.0 and engine_result.duration_seconds > 0:
            cores = psutil.cpu_count(logical=True) or 1
            total_host_cpu_sec = engine_result.duration_seconds * cores

        # Host active CPU time logically encloses task CPU time; prevent anomalies where host delta < task delta
        if total_host_cpu_sec < total_task_cpu_sec:
            total_host_cpu_sec = total_task_cpu_sec

        # 2. CPU Allocation
        cpu_attribution = CPUAllocator.allocate(
            task_cpu_sec=total_task_cpu_sec,
            host_cpu_sec=total_host_cpu_sec,
            host_cpu_energy_kwh=engine_result.cpu_energy_kwh,
            engine_name=engine_result.engine_name,
        )

        # 3. RAM Allocation
        ram_attribution = RAMAllocator.allocate(
            task_mean_rss_bytes=mean_task_rss,
            host_total_ram_bytes=total_host_ram,
            host_ram_energy_kwh=engine_result.ram_energy_kwh,
            engine_name=engine_result.engine_name,
        )

        # 4. GPU Allocation
        gpu_attribution = GPUAllocator.allocate(
            has_discrete_gpu=has_discrete_gpu,
            host_gpu_energy_kwh=engine_result.gpu_energy_kwh,
            task_gpu_utilization=0.0,
        )

        # 5. Sum included components
        total_kwh = 0.0
        included_components = []
        for comp in [cpu_attribution, ram_attribution, gpu_attribution]:
            if comp.is_included_in_task_total:
                total_kwh += comp.attributed_energy_kwh
                included_components.append(comp.component_name)

        total_joules = total_kwh * 3_600_000.0

        # 6. Carbon calculation (gCO2e and kgCO2e)
        co2e_g = total_kwh * carbon_intensity_g_kwh
        co2e_kg = co2e_g / 1000.0

        # 7. Determine Completeness Status
        if engine_result.engine_name == "eco2ai":
            completeness = CompletenessStatus.ESTIMATED_MODEL
            warnings.append("eco2AI uses TDP modeling rather than hardware RAPL sensor counters.")
        elif "cpu" in included_components and "ram" in included_components:
            completeness = CompletenessStatus.COMPLETE
        elif "cpu" in included_components:
            completeness = CompletenessStatus.PARTIAL_CPU_ONLY
            warnings.append("RAM or GPU energy unallocated; partial task energy displayed.")
        else:
            completeness = CompletenessStatus.UNAVAILABLE
            warnings.append("No component energy could be allocated; task total is unavailable.")

        if not has_discrete_gpu:
            warnings.append("Host utilizes integrated graphics; standalone GPU power is unallocated.")

        return AttributionSummary(
            session_id=session_id,
            engine_name=engine_result.engine_name,
            completeness=completeness,
            duration_seconds=engine_result.duration_seconds,
            task_cpu_time_sec=round(total_task_cpu_sec, 4),
            host_cpu_time_sec=round(total_host_cpu_sec, 4),
            cpu_attribution_ratio=cpu_attribution.allocation_ratio,
            components={
                "cpu": cpu_attribution,
                "ram": ram_attribution,
                "gpu": gpu_attribution,
            },
            total_attributed_energy_kwh=round(total_kwh, 9),
            total_attributed_energy_joules=round(total_joules, 4),
            total_attributed_co2e_g=round(co2e_g, 6),
            total_attributed_co2e_kg=round(co2e_kg, 9),
            carbon_intensity_g_kwh=carbon_intensity_g_kwh,
            carbon_region=carbon_region,
            warnings=warnings,
        )
