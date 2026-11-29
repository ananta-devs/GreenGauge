# Database Schema Design (SQLite / SQLAlchemy)

## 1. Relational Entity Overview
The local SQLite database (`greengauge.db`) uses the following schema:

```text
┌──────────────┐       ┌──────────────────────┐       ┌──────────────────────┐
│    tasks     │ 1───* │  tracking_sessions   │ 1───* │ process_memberships  │
└──────────────┘       └──────────────────────┘       └──────────────────────┘
                                  │ 1                            │ 1
                                  │                              │
                                  ├─* ┌────────────────────────┐ ├─* ┌─────────────────────┐
                                  │   │  energy_measurements   │ │   │   process_metrics   │
                                  │   └────────────────────────┘ │   └─────────────────────┘
                                  │                              │
                                  └─* ┌────────────────────────┐ ┘
                                      │  attribution_results   │
                                      └────────────────────────┘
```

## 2. Table Specifications
- `tasks`: `id` (UUID), `name` (VARCHAR), `category` (VARCHAR), `description` (TEXT), `created_at` (TIMESTAMP).
- `tracking_sessions`: `id` (UUID), `task_id` (FK), `measurement_engine` (VARCHAR: `codecarbon` | `eco2ai`), `tracking_mode` (VARCHAR: `attached_task` | `managed_workload`), `status` (VARCHAR: `active` | `completed` | `aborted`), `start_time` (TIMESTAMP), `stop_time` (TIMESTAMP), `duration_seconds` (FLOAT), `carbon_intensity_g_kwh` (FLOAT), `carbon_region` (VARCHAR), `raw_output_path` (VARCHAR).
- `process_memberships`: `id` (UUID), `session_id` (FK), `pid` (INTEGER), `ppid` (INTEGER), `create_time` (FLOAT), `name` (VARCHAR), `exe_path` (VARCHAR), `is_root` (BOOLEAN), `start_time` (TIMESTAMP), `exit_time` (TIMESTAMP).
- `process_metrics`: `id` (INTEGER AUTOINCREMENT), `membership_id` (FK), `timestamp` (TIMESTAMP), `cpu_time_user` (FLOAT), `cpu_time_system` (FLOAT), `cpu_percent` (FLOAT), `rss_bytes` (BIGINT), `vms_bytes` (BIGINT).
- `energy_measurements`: `id` (INTEGER AUTOINCREMENT), `session_id` (FK), `timestamp` (TIMESTAMP), `cpu_energy_kwh` (FLOAT), `ram_energy_kwh` (FLOAT), `gpu_energy_kwh` (FLOAT), `total_energy_kwh` (FLOAT), `co2_emissions_kg` (FLOAT), `engine_type` (VARCHAR).
- `attribution_results`: `id` (UUID), `session_id` (FK), `task_cpu_time_sec` (FLOAT), `host_cpu_time_sec` (FLOAT), `cpu_attribution_ratio` (FLOAT), `attributed_cpu_kwh` (FLOAT), `attributed_ram_kwh` (FLOAT), `attributed_total_kwh` (FLOAT), `attributed_co2e_g` (FLOAT), `completeness` (VARCHAR), `notes` (TEXT).
