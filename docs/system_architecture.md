# System Architecture

## 1. High-Level Architecture
GreenGauge follows a modular monolithic architecture running locally on the user's workstation. It separates process monitoring, energy measurement, mathematical attribution, and data persistence into cleanly decoupled boundaries.

```text
┌─────────────────────────────────────────────────────────────┐
│                       User Interface                        │
│         React + TypeScript + Tailwind (Phase 3)             │
└──────────────────────────────┬──────────────────────────────┘
                               │ HTTP / JSON (127.0.0.1)
┌──────────────────────────────▼──────────────────────────────┐
│                    FastAPI Web Service                      │
│            Task & Session Lifecycle Controller              │
└──────────────┬───────────────────────────────┬──────────────┘
               │                               │
┌──────────────▼─────────────┐   ┌─────────────▼──────────────┐
│ Process Discovery & Sampler│   │  Measurement Engine Layer  │
│ - psutil sampling loop     │   │ - CodeCarbon Adapter       │
│ - (PID, create_time) map   │   │ - eco2AI Adapter           │
│ - Dynamic descendant tree  │   │ - Mutual exclusion mutex   │
└──────────────┬─────────────┘   └─────────────┬──────────────┘
               │                               │
               │   Process CPU/RAM             │  Host Energy
               │   Interval Metrics            │  Readings
               │                               │
               └───────────────┬───────────────┘
                               │
               ┌───────────────▼───────────────┐
               │    Task Attribution Engine    │
               │ - Proportional CPU Allocation │
               │ - Memory Share Apportionment  │
               │ - GPU Attribution Guard       │
               │ - Epistemic Provenance Marker │
               └───────────────┬───────────────┘
                               │
               ┌───────────────▼───────────────┐
               │   Carbon Intensity Service    │
               │ - Regional Emission Factor    │
               │ - gCO2e Calculation           │
               └───────────────┬───────────────┘
                               │
               ┌───────────────▼───────────────┐
               │  Persistence & Reports        │
               │ - SQLite Relational Store     │
               │ - Structured JSON / CSV Export│
               └───────────────────────────────┘
```

## 2. Core Modules
1. **`greengauge.monitoring`:** Interrogates host hardware (CPU, RAM, GPU), detecting capabilities, core counts, and measurement interfaces.
2. **`greengauge.processes`:** Discovers running processes, builds parent-child relationship trees, samples resource usage, and tracks process lifetimes across terminations and spawns.
3. **`greengauge.measurement`:** Provides standard lifecycle methods (`start()`, `stop()`, `get_metrics()`) wrapping CodeCarbon and eco2AI under strict mutual exclusion.
4. **`greengauge.attribution`:** Computes the mathematical attribution of system-level energy to task processes.
5. **`greengauge.carbon`:** Calculates carbon footprint from attributed energy and grid intensity factors.
6. **`greengauge.reporting`:** Formats and exports comprehensive session reports.
