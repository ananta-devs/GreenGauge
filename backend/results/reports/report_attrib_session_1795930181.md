# GreenGauge Task Report: Train ML Model & NumPy Matrix Processing
- **Session ID:** `attrib_session_1795930181`
- **Category:** Machine Learning
- **Duration:** 4.98 seconds
- **Measurement Engine:** codecarbon (machine mode)
- **Completeness Status:** `COMPLETE`

## 1. Environmental Footprint
- **Total Task Attributed Energy:** **`0.000003 kWh`** (9.25 J)
- **Estimated Equivalent Emissions:** **`0.0018 gCO₂e`** (0.000002 kgCO₂e)
- **Grid Carbon Intensity:** 708.2 gCO₂e/kWh (Region: IN)

## 2. Component Attribution Breakdown
| Component | Epistemic Class | Host Source Energy | Attribution Ratio | Attributed Task Energy | Notes |
|---|---|---|---|---|---|
| CPU | `attributed_task_estimate` | 0.000017 kWh | 0.1423 | 0.000002 kWh | Attributed using codecarbon host energy reading. |
| RAM | `attributed_task_estimate` | 0.000013 kWh | 0.0084 | 0.000000 kWh | Proportional allocation of codecarbon empirical RAM model. |
| GPU | `unsupported_or_unallocated` | 0.000000 kWh | 0.0000 | 0.000000 kWh | Host uses integrated GPU without standalone energy telemetry. |

## 3. Hardware Profile
- **CPU:** 12th Gen Intel(R) Core(TM) i5-1235U (10 cores, 12 threads)
- **RAM:** 15.679 GB Total (2.898 GB Available)
- **OS:** Windows 10.0.26300

## 4. Tracked Processes
| PID | PPID | Process Name | Role | Status | CPU Time (s) | Peak RSS (MB) |
|---|---|---|---|---|---|---|
| 16676 | 11072 | `python.exe` | Root | exited | 0.00 | 5.0 |
| 16396 | 11072 | `python.exe` | Root | exited | 0.00 | 4.6 |
| 2468 | 16676 | `python.exe` | Child | exited | 3.41 | 144.0 |

## 5. Epistemic Warnings & Notes
- ⚠️ Host utilizes integrated graphics; standalone GPU power is unallocated.