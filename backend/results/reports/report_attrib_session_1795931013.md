# GreenGauge Task Report: Train ML Model & NumPy Matrix Processing
- **Session ID:** `attrib_session_1795931013`
- **Category:** Machine Learning
- **Duration:** 10.25 seconds
- **Measurement Engine:** codecarbon (machine mode)
- **Completeness Status:** `COMPLETE`

## 1. Environmental Footprint
- **Total Task Attributed Energy:** **`0.000004 kWh`** (15.18 J)
- **Estimated Equivalent Emissions:** **`0.0030 gCO₂e`** (0.000003 kgCO₂e)
- **Grid Carbon Intensity:** 708.2 gCO₂e/kWh (Region: IN)

## 2. Component Attribution Breakdown
| Component | Epistemic Class | Host Source Energy | Attribution Ratio | Attributed Task Energy | Notes |
|---|---|---|---|---|---|
| CPU | `attributed_task_estimate` | 0.000027 kWh | 0.1506 | 0.000004 kWh | Attributed using codecarbon host energy reading. |
| RAM | `attributed_task_estimate` | 0.000028 kWh | 0.0074 | 0.000000 kWh | Proportional allocation of codecarbon empirical RAM model. |
| GPU | `unsupported_or_unallocated` | 0.000000 kWh | 0.0000 | 0.000000 kWh | Host uses integrated GPU without standalone energy telemetry. |

## 3. Hardware Profile
- **CPU:** 12th Gen Intel(R) Core(TM) i5-1235U (10 cores, 12 threads)
- **RAM:** 15.679 GB Total (3.501 GB Available)
- **OS:** Windows 10.0.26300

## 4. Tracked Processes
| PID | PPID | Process Name | Role | Status | CPU Time (s) | Peak RSS (MB) |
|---|---|---|---|---|---|---|
| 14412 | 1480 | `python.exe` | Root | exited | 0.00 | 5.0 |
| 16408 | 1480 | `python.exe` | Root | exited | 0.00 | 5.0 |
| 7484 | 14412 | `python.exe` | Child | exited | 8.59 | 145.1 |
| 18300 | 16408 | `python.exe` | Child | exited | 6.00 | 37.0 |

## 5. Epistemic Warnings & Notes
- ⚠️ Host utilizes integrated graphics; standalone GPU power is unallocated.