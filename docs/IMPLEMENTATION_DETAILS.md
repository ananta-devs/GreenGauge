# Implementation Details — GreenGauge

## 1. Measurement Engines (`measurement/`)
- **CodeCarbon (`codecarbon_adapter.py`)** and **eco2AI (`eco2ai_adapter.py`)** are wrapped behind a common `BaseMeasurementAdapter` interface (`base_adapter.py`).
- `engine_selector.py` selects the configured engine (`codecarbon` by default).

## 2. Process Tree Tracking (`processes/`)
- `process_discovery.py` and `process_tree.py` identify target processes and their child/descendant PIDs using `psutil`.
- `process_sampler.py` periodically samples CPU time, memory (RSS), and host snapshots.

## 3. Task Attribution (`attribution.py`)
- `TaskAttributionEngine` combines host-level energy measurements with per-process CPU, RAM, and GPU usage shares (`CPUAllocator`, `RAMAllocator`, `GPUAllocator`).
- Each attributed component is tagged with epistemic provenance (`EpistemicClass`, `CompletenessStatus`).

## 4. Carbon Emissions (`carbon.py`)
- Uses `CARBON_INTENSITY_DATABASE` (with India CEA baseline `708.2 gCO₂e/kWh` as default `IN` region) to compute `co2e_g = total_kwh * carbon_intensity_g_kwh`.
