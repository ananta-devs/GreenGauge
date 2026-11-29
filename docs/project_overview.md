# GreenGauge: Task-Specific Energy Consumption and CO₂ Emission Tracking Platform

## 1. Executive Summary
GreenGauge is an academic and developer-oriented platform designed to measure and estimate the environmental footprint (energy consumption in kWh and carbon dioxide equivalent emissions in gCO₂e/kgCO₂e) of user-defined, multi-process computing workloads on local workstations (initially targeting Windows 11).

Unlike whole-system monitors that capture all background operating system activity, and unlike isolated ML benchmark scripts that only measure code executed within a single Python thread, GreenGauge introduces a **Task Attribution Engine**. This engine maps logical user tasks—comprising one or more arbitrary, externally running process roots and their dynamic process trees—to hardware and library-level energy telemetry collected via CodeCarbon and eco2AI.

## 2. Academic Project Identity
- **Academic Title:** CO₂ Emission and Energy Consumption Tracker
- **Project Type:** MCA Minor Project — Green Computing / Green AI
- **Core Target Platform:** Windows 11 (Intel Core i5 12th Gen / 16GB RAM / Intel integrated graphics baseline)
- **Primary Languages:** Python (Backend), TypeScript / React (Frontend)
- **Measurement Libraries:** CodeCarbon, eco2AI, psutil, PyNVML

## 3. Core Problems Addressed
1. **Whole-System Noise:** Existing hardware energy monitors measure the entire workstation, obscuring whether energy was consumed by the developer's compile/training task or background system services, updates, and indexing.
2. **Library Attachment Limitations:** CodeCarbon and eco2AI do not natively attach to arbitrary, pre-existing external Windows process trees across multiple application boundaries (e.g. VS Code + integrated terminal + build process).
3. **Double Counting & Measurement Conflation:** Existing research often conflates direct electrical readings with empirical estimations or combines multiple measurement engines concurrently, causing double-counting.
4. **Transparency & Epistemic Honesty:** Many tools claim "exact" or "real-time direct electrical measurement" on consumer laptops lacking Intel RAPL or discrete GPU sensors. GreenGauge establishes clear provenance distinguishing direct sensor measurements, empirical library estimations, and proportional process-attribution models.

## 4. Key Architectural Pillars
- **Decoupled Process Discovery:** Process monitoring using `(PID, create_time)` identity pairs, dynamic descendant discovery, and access-denied handling via `psutil`.
- **Measurement Adapters:** Encapsulated adapters for CodeCarbon and eco2AI operating in mutually exclusive sessions to avoid hardware counter contention and double-counting.
- **Task Attribution Engine:** Mathematical proportional allocation of host CPU time, memory residency, and device GPU usage to logical multi-process tasks.
- **Provable Provenance:** Every metric record includes component status (`attributed_estimate`, `direct_measurement`, `device_context_only`, or `unsupported`), uncertainty boundaries, and carbon intensity metadata.
