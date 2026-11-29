# GreenGauge Task Report: Train ML Model & NumPy Matrix Processing
- **Session ID:** `attrib_session_1795928864`
- **Category:** Machine Learning
- **Duration:** 6.05 seconds
- **Measurement Engine:** codecarbon (machine mode)
- **Completeness Status:** `COMPLETE`

## 1. Environmental Footprint
- **Total Task Attributed Energy:** **`0.000003 kWh`** (10.62 J)
- **Estimated Equivalent Emissions:** **`0.0021 gCO₂e`** (0.000002 kgCO₂e)
- **Grid Carbon Intensity:** 708.2 gCO₂e/kWh (Region: IN)

## 2. Component Attribution Breakdown
| Component | Epistemic Class | Host Source Energy | Attribution Ratio | Attributed Task Energy | Notes |
|---|---|---|---|---|---|
| CPU | `attributed_task_estimate` | 0.000021 kWh | 0.1325 | 0.000003 kWh | Attributed using codecarbon host energy reading. |
| RAM | `attributed_task_estimate` | 0.000016 kWh | 0.0079 | 0.000000 kWh | Proportional allocation of codecarbon empirical RAM model. |
| GPU | `unsupported_or_unallocated` | 0.000000 kWh | 0.0000 | 0.000000 kWh | Host uses integrated GPU without standalone energy telemetry. |

## 3. Hardware Profile
- **CPU:** 12th Gen Intel(R) Core(TM) i5-1235U (10 cores, 12 threads)
- **RAM:** 15.679 GB Total (2.392 GB Available)
- **OS:** Windows 10.0.26300

## 4. Tracked Processes
| PID | PPID | Process Name | Role | Status | CPU Time (s) | Peak RSS (MB) |
|---|---|---|---|---|---|---|
| 14720 | 14036 | `python.exe` | Root | exited | 0.03 | 5.0 |
| 9084 | 14036 | `python.exe` | Root | exited | 0.00 | 0.0 |
| 2164 | 14720 | `python.exe` | Child | exited | 7.34 | 143.4 |

## 5. Epistemic Warnings & Notes
- ⚠️ Host utilizes integrated graphics; standalone GPU power is unallocated.