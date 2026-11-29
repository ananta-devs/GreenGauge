# Measurement Data Flow

```text
[Hardware Sensors / OS EMI]
           │
           ▼
[Measurement Adapter (CodeCarbon / eco2AI)] ────────┐
           │                                        │ Raw CSV output
           │ Host Energy Metrics (kWh)              │ (Preserved verbatim)
           ▼                                        ▼
[Attribution Engine] ◄──────── [Process Sampler: Task CPU Time / Host CPU Time]
           │
           │ Attributed Task Energy (kWh)
           ▼
[Carbon Intensity Service] ◄── [Regional Emission Factor (gCO2e/kWh)]
           │
           │ Attributed Emissions (gCO2e)
           ▼
[Session Report Generator]
           │
           ├── Normalized JSON Report
           ├── Attribution CSV Summary
           └── Database Record
```
