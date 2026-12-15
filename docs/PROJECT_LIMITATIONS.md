# Project Limitations — GreenGauge

1. **Software-Estimated Power:** On systems without hardware RAPL/NVML power sensors, CodeCarbon and eco2AI fall back to TDP-based software estimation rather than direct watt-meter readings.
2. **Localhost Only:** Designed as a single-user, local-first desktop/academic tool with no authentication or multi-user access control.
3. **Process Attribution Granularity:** Energy attribution to individual processes is proportional to CPU/RAM/GPU utilization shares, which is an approximation of true per-process power draw.
4. **Static Carbon Intensity:** Uses a static regional emission factor table (e.g., `708.2 gCO₂e/kWh` for India) rather than live grid telemetry APIs.
