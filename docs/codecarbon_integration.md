# CodeCarbon Integration

## 1. Library Overview
- **Library:** CodeCarbon (Version 3.3.3)
- **Official Documentation:** https://docs.codecarbon.io/
- **GitHub:** https://github.com/mlco2/codecarbon

## 2. Capabilities on Windows 11
During hardware detection and verification on our Intel Core i5 12th Gen development laptop, CodeCarbon identified:
- **CPU Tracking:** Windows Energy Meter Interface (`windows_emi`), reading Intel RAPL energy counters via Windows system interfaces.
- **RAM Tracking:** Hardware-agnostic empirical RAM power estimation model based on installed RAM capacity (15.68 GB, consuming ~10W modeled power).
- **GPU Tracking:** Unspecified (correctly identifies 0 dedicated GPUs on Intel Iris Xe graphics).

## 3. Tracking Modes Evaluated
1. **Machine Mode (`tracking_mode="machine"`):**
   - Monitors aggregate workstation energy.
   - Used by GreenGauge as the baseline host energy feed into the Task Attribution Engine.
2. **Process Mode (`tracking_mode="process"`):**
   - Monitors only the current Python process running the tracker and immediate descendants.
   - Used by GreenGauge in Managed Workload Mode (Mode B) when executing a Python script or command.
   - **Crucial Architectural Rule:** Process mode is not used for attached external tasks (Mode A) because CodeCarbon cannot attach to arbitrary external Windows PIDs.

## 4. GreenGauge CodeCarbon Adapter (`CodeCarbonAdapter`)
The adapter implements standard lifecycle methods:
- `start(session_id, mode, interval_sec, project_name)`
- `stop() -> EngineMeasurementResult`
- `get_live_reading() -> IntermediateReading`
- Handles clean shutdown and CSV telemetry extraction.
