# Scope and Limitations

## 1. Project Scope
- **Operating Environment:** Windows 11 (64-bit). The architecture is designed with cross-platform abstractions to support Linux and macOS in future iterations.
- **Hardware Profile:** Consumer laptop baseline consisting of Intel Core i5 12th Generation (i5-1235U), 16GB DDR4/DDR5 RAM, and integrated Intel Iris Xe Graphics.
- **Process Boundaries:** Supports tasks consisting of one or more root process identifiers and dynamically detected child/descendant processes across arbitrary execution boundaries.
- **Measurement Engines:** CodeCarbon (v3.3.3) and eco2AI (v0.3.12).
- **Execution Modes:**
  - *Attached Multi-Process Mode (Mode A):* Attaches resource sampling to existing user applications (e.g. IDEs, terminals) and derives task energy via the Task Attribution Engine.
  - *Managed Workload Mode (Mode B):* Launches controlled processes (e.g., Python scripts, pytest, compilers) and tracks them directly.

## 2. Technical Limitations & Epistemic Boundaries
1. **Windows RAPL Hardware Access:** Direct MSR-based Intel RAPL access typically requires kernel-level drivers (e.g. WinRing0) which are often blocked by Windows Hypervisor-Protected Code Integrity (HVCI) and modern secure boot. CodeCarbon on Windows 11 utilizes the Windows Energy Meter Interface (Windows EMI) or thermal design power (TDP) modeling when direct MSR access is restricted.
2. **Integrated GPU Telemetry:** Intel integrated graphics shares package power with the CPU cores. Windows does not expose a standalone electrical power rail sensor for integrated GPUs through standard user-mode APIs. GPU power is therefore marked as integrated/unallocated unless a discrete GPU (NVIDIA via NVML) is detected.
3. **RAM Power Estimation:** Physical RAM modules do not contain onboard power meters. Both CodeCarbon and eco2AI use empirical power models (e.g. 0.375 W/GB or fixed TDP estimates) rather than direct current shunt measurements. RAM energy is clearly labeled as an empirical estimate.
4. **PID Reuse in Windows:** Windows recycles Process IDs rapidly upon process termination. Using PID alone as a primary key introduces race conditions and data corruption. GreenGauge mitigates this by uniquely keying all processes by `(PID, create_time)`.
5. **Double-Counting Avoidance:** CodeCarbon and eco2AI cannot be executed simultaneously for a single workload. They must be evaluated sequentially in separate tracking sessions.
