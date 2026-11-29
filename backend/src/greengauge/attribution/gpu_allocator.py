"""GPU energy attribution allocator with strict guardrails against false attribution."""

from .provenance import ComponentAttribution, EpistemicClass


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
