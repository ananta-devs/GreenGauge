"""Task Attribution Engine synthesizing host measurements into task-specific environmental metrics."""

from typing import Dict, List, Optional
import psutil

from .provenance import (
    AttributionSummary,
    ComponentAttribution,
    CompletenessStatus,
    EpistemicClass,
)
from .cpu_allocator import CPUAllocator
from .ram_allocator import RAMAllocator
from .gpu_allocator import GPUAllocator
from ..measurement.base_adapter import RawEngineResult
from ..processes.process_sampler import TaskIntervalObservation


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
