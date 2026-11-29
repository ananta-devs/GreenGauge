# Component Architecture

```text
+-----------------------------------------------------------------------------------+
|                                 GreenGauge Core                                   |
+-----------------------------------------------------------------------------------+
|  backend.greengauge.monitoring                                                    |
|  ├── HardwareDetector       : Probes CPU model, cores, RAM, GPU, and RAPL/EMI    |
|  ├── CPUMonitor             : Samples host-wide active CPU time & utilization     |
|  ├── MemoryMonitor          : Samples host RAM consumption                        |
|  └── GPUMonitor             : Probes NVML (NVIDIA) or notes integrated graphics   |
+-----------------------------------------------------------------------------------+
|  backend.greengauge.processes                                                     |
|  ├── ProcessDiscovery       : Enumerates running user processes & captures fields |
|  ├── ProcessTree            : Resolves hierarchical descendant relationships      |
|  ├── ProcessSampler         : Periodic sampler capturing delta CPU & RAM metrics  |
|  └── MembershipManager      : Manages (PID, create_time) membership state         |
+-----------------------------------------------------------------------------------+
|  backend.greengauge.measurement                                                   |
|  ├── BaseMeasurementAdapter : Abstract interface for engines                     |
|  ├── CodeCarbonAdapter      : Encapsulates CodeCarbon (Windows EMI & RAM model)   |
|  ├── Eco2AIAdapter          : Encapsulates eco2AI (TDP & utilization model)       |
|  └── EngineSelector         : Manages engine lifecycle & enforces mutual exclusion|
+-----------------------------------------------------------------------------------+
|  backend.greengauge.attribution                                                   |
|  ├── CPUAllocator           : Computes alpha_cpu = delta_tau_task / delta_tau_host|
|  ├── RAMAllocator           : Computes alpha_ram = RAM_task / RAM_total           |
|  ├── GPUAllocator           : Attributes discrete GPU or marks integrated         |
|  └── AttributionEngine      : Synthesizes attributed energy & provenance metadata |
+-----------------------------------------------------------------------------------+
|  backend.greengauge.carbon                                                        |
|  ├── CarbonIntensityService : Regional grid emission factor provider             |
|  └── EmissionsCalculator    : Converts kWh to gCO2e with source provenance        |
+-----------------------------------------------------------------------------------+
|  backend.greengauge.reporting                                                     |
|  ├── ReportService          : Formats completed session reports                   |
|  └── ExportService          : Serializes to JSON, CSV, and Markdown               |
+-----------------------------------------------------------------------------------+
```
