# Requirements Specification

## 1. Functional Requirements (FR)
- **FR-1 (Hardware Detection):** The system shall detect CPU model, logical/physical core counts, total/available RAM, GPU device availability, and measurement driver support upon startup.
- **FR-2 (Process Enumeration & Search):** The system shall enumerate running user processes, providing PID, PPID, name, executable path (where permitted), CPU usage, and memory usage.
- **FR-3 (Multi-Root Task Definition):** The user shall be able to define a logical task with a name, category, and multiple independent process roots.
- **FR-4 (Child Process Resolution):** The system shall automatically discover child and descendant processes spawned by selected process roots and include them in the task scope.
- **FR-5 (PID Reuse Protection):** The system shall uniquely identify processes using `(PID, create_time)` pairs.
- **FR-6 (Engine Mutex):** The system shall enforce mutual exclusion between measurement engines (CodeCarbon vs eco2AI), rejecting concurrent tracking requests.
- **FR-7 (Task-Specific Attribution):** The system shall calculate active CPU time and memory shares of the task process set relative to host-wide consumption to attribute energy proportionally.
- **FR-8 (Carbon Intensity Calculation):** The system shall calculate equivalent emissions based on regional carbon intensity (gCO₂e/kWh) with full source provenance.
- **FR-9 (Export & Reporting):** The system shall generate structured JSON and CSV reports detailing duration, energy, emissions, hardware info, and attribution methodology.

## 2. Non-Functional Requirements (NFR)
- **NFR-1 (Sampling Overhead):** Process sampling shall consume less than 1.5% CPU overhead on the development hardware.
- **NFR-2 (Local-First Security):** The system shall bind to `127.0.0.1` by default and avoid sending telemetry to external or remote servers.
- **NFR-3 (Robustness & Error Handling):** Access-denied errors on privileged system processes (e.g. `csrss.exe`, anti-virus) shall be handled gracefully without crashing the sampling loop.
- **NFR-4 (Transparency & Provenance):** Every generated report must clearly identify whether each component metric is directly measured, modeled, or attributed.
