# eco2AI Integration

## 1. Library Overview
- **Library:** eco2AI (Version 0.3.12)
- **PyPI / GitHub:** https://github.com/sb-ai-lab/Eco2AI

## 2. Windows 11 Capabilities & Technical Characteristics
- **CPU Identification:** Uses system queries to identify CPU model (correctly identifies `12th Gen Intel(R) Core(TM) i5-1235U` with a reference TDP of 15.0W).
- **Consumption Model:** Calculates energy consumption using CPU utilization percentages multiplied by hardware TDP reference values and elapsed time.
- **Emission Factor:** Supports country ISO-Alpha-2 code lookup (e.g. `IN` for India, ~708 gCO₂e/kWh) or explicit user-defined emission levels (kg CO₂ / MWh).
- **GPU Handling:** Attempts NVML query; gracefully reports 0 devices when discrete GPU is absent.

## 3. Dependency Conflict Resolution
- **Identified Conflict 1 (`pkg_resources`):** eco2AI calls `from pkg_resources import resource_stream` in `tools_cpu.py`. Recent `setuptools >= 70.0` deprecates/removes legacy `pkg_resources`.
  *Resolution:* Pinned `setuptools==69.5.1` in the project manifest.
- **Identified Conflict 2 (`LossySetitemError` in Pandas):** In modern pandas (`>=2.2.0` / 3.x), assigning row arrays with string `'N/A'` values to pre-allocated numerical DataFrame columns raises `LossySetitemError` and `TypeError: Invalid value 'N/A' for dtype 'float64'`.
  *Resolution:* Pinned `pandas==2.1.4` and `numpy==1.26.4`. This satisfies eco2AI's internal schema requirements while keeping pandas fully functional for all other data analysis tasks.

## 4. GreenGauge eco2AI Adapter (`Eco2AIAdapter`)
- Implements standard lifecycle: `start()`, `stop()`, `get_metrics()`.
- Captures energy (kWh), emissions (kg CO₂), duration, and hardware metadata.
- Operates under strict mutual exclusion with CodeCarbon.
