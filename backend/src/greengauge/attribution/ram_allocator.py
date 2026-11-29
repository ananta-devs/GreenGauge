"""RAM energy attribution allocator."""

from .provenance import ComponentAttribution, EpistemicClass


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
