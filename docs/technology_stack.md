# Technology Stack

## 1. Programming Languages & Runtime
- **Runtime:** Python 3.11 (specifically 3.11.18 64-bit on Windows 11).
  *Rationale:* Provides verified binary wheel compatibility across numpy, scipy, pandas, scikit-learn, psutil, and resolves legacy setuptools requirements for eco2AI while maintaining compatibility with CodeCarbon 3.x.
- **Frontend Runtime (Phase 3):** Node.js 20+ / TypeScript 5.x.

## 2. Core Python Dependencies & Purpose
| Dependency | Version | Primary Purpose | Notes |
|---|---|---|---|
| `codecarbon` | 3.3.3 | Primary energy measurement engine | Provides Windows EMI (RAPL) CPU tracking and RAM power estimation model. |
| `eco2ai` | 0.3.12 | Secondary energy measurement engine | Provides empirical TDP/utilization energy models and regional carbon lookup. |
| `pandas` | 2.1.4 | Data normalization & tabular manipulation | Pinned to `<2.2.0` to preserve compatibility with eco2AI's internal CSV indexing logic. |
| `numpy` | 1.26.4 | Numerical routines & synthetic workloads | Standard high-performance mathematical array library. |
| `psutil` | 7.2.2 | Cross-platform process and system monitoring | Captures PID, PPID, CPU times, memory (RSS/VMS), and child process hierarchies. |
| `pynvml` / `nvidia-ml-py` | 13.0.1 / 13.615.71 | GPU management & power telemetry | Queries NVIDIA NVML if dedicated GPU is available. |
| `scikit-learn` | 1.9.1 | Machine learning workloads & benchmarks | Used for controlled ML training workloads. |
| `pydantic` | 2.14.4 | Data validation & schema serialization | Enforces data structures for tasks, processes, metrics, and reports. |
| `setuptools` | 69.5.1 | Packaging utilities | Pinned to `<70.0.0` to provide `pkg_resources` imported by eco2AI. |
| `pytest` | 9.2.0 | Unit and integration testing framework | Automated test execution. |

## 3. Database & Storage Architecture
- **Engine:** SQLite 3 (local file-based, zero-configuration, robust ACID transactions).
- **ORM (Phase 2):** SQLAlchemy with Alembic migrations.

## 4. Frontend Technology Stack (Phase 3)
- **Framework:** React 18 / Vite
- **Language:** TypeScript
- **Styling:** Tailwind CSS
- **Charts:** Recharts
- **Icons:** Lucide React
