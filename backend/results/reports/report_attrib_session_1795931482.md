# GreenGauge Task Report: Train ML Model & NumPy Matrix Processing
- **Session ID:** `attrib_session_1795931482`
- **Category:** Machine Learning
- **Duration:** 8.65 seconds
- **Measurement Engine:** codecarbon (machine mode)
- **Completeness Status:** `COMPLETE`

## 1. Environmental Footprint
- **Total Task Attributed Energy:** **`0.000002 kWh`** (6.42 J)
- **Estimated Equivalent Emissions:** **`0.0013 gCO₂e`** (0.000001 kgCO₂e)
- **Grid Carbon Intensity:** 708.2 gCO₂e/kWh (Region: IN)

## 2. Component Attribution Breakdown
| Component | Epistemic Class | Host Source Energy | Attribution Ratio | Attributed Task Energy | Notes |
|---|---|---|---|---|---|
| CPU | `attributed_task_estimate` | 0.000014 kWh | 0.1196 | 0.000002 kWh | Attributed using codecarbon host energy reading. |
| RAM | `attributed_task_estimate` | 0.000015 kWh | 0.0086 | 0.000000 kWh | Proportional allocation of codecarbon empirical RAM model. |
| GPU | `unsupported_or_unallocated` | 0.000000 kWh | 0.0000 | 0.000000 kWh | Host uses integrated GPU without standalone energy telemetry. |

## 3. Hardware Profile
- **CPU:** 12th Gen Intel(R) Core(TM) i5-1235U (10 cores, 12 threads)
- **RAM:** 15.679 GB Total (4.114 GB Available)
- **OS:** Windows 10.0.26300

## 4. Tracked Processes
| PID | PPID | Process Name | Role | Status | CPU Time (s) | Peak RSS (MB) |
|---|---|---|---|---|---|---|
| 2312 | 17888 | `python.exe` | Root | exited | 0.02 | 5.0 |
| 16392 | 17888 | `python.exe` | Root | exited | 0.02 | 5.0 |
| 13760 | 2312 | `python.exe` | Child | exited | 8.17 | 144.8 |
| 1516 | 16392 | `python.exe` | Child | exited | 0.05 | 9.3 |

## 5. Epistemic Warnings & Notes
- ⚠️ Host utilizes integrated graphics; standalone GPU power is unallocated.