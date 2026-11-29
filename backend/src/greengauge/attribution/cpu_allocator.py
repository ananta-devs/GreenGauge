"""CPU energy attribution allocator."""

from typing import Tuple
from .provenance import ComponentAttribution, EpistemicClass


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
