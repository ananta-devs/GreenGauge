# Objectives

## 1. Primary Objectives
The primary objective of GreenGauge is to build a reliable, academically defensible, local-first platform to measure and estimate the environmental impact of user-defined computing workloads.

## 2. Specific Academic Objectives (MCA Minor Project)
1. **Multi-Process Resource Discovery:** Implement continuous monitoring of CPU, RAM, and GPU resource usage across multi-process tasks on Windows 11 using robust `(PID, create_time)` identity pairs.
2. **Process Tree & Descendant Tracking:** Track arbitrarily spawned child and grandchild processes (e.g. VS Code spawning terminals, Python scripts, compiler chains) dynamically without requiring predefined process architectures.
3. **Background Noise Filtering:** Filter unrelated background operating system activity by attributing energy consumption proportionally based on measured CPU active time and memory utilization.
4. **Energy Measurement Engine Integration:** Integrate CodeCarbon and eco2AI through isolated, modular adapters to capture CPU, RAM, and GPU power and energy metrics without mutual interference.
5. **Regional Carbon Intensity Modeling:** Convert energy consumption (kWh) into carbon dioxide equivalent emissions (gCO₂e/kgCO₂e) using regional grid carbon intensity coefficients with explicit source provenance and offline fallback.
6. **Controlled Workload Evaluation:** Provide benchmarking scripts to evaluate CPU-intensive, numerical computing, multi-process, and machine-learning workloads.
7. **Structured Reporting & Analytics:** Produce machine-readable JSON and CSV reports with detailed attribution breakdowns, confidence markers, and provenance metadata.
8. **Academic Transparency:** Explicitly delineate directly measured electrical values, library-modeled estimates, and proportional process-attribution estimates.
