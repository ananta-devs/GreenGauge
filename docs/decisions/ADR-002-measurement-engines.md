# ADR-002: Dual Measurement Engines with Strict Mutual Exclusion

## Status
Accepted

## Context
The project synopsis specifies both CodeCarbon and eco2AI as measurement engines. However, both libraries probe host hardware performance registers and OS power counters. Running them concurrently results in hardware counter contention, distorted measurements, and duplicate counting.

## Decision
1. Implement independent adapters (`CodeCarbonAdapter` and `Eco2AIAdapter`) conforming to a unified `BaseMeasurementAdapter` interface.
2. Enforce mutual exclusion: only one measurement engine may be active on the host at any time.
3. Provide an explicit engine comparison mode that executes workloads sequentially under identical hardware and configuration conditions.
4. Never sum or combine energy readings from both engines.

## Consequences
- Eliminates double-counting and resource contention.
- Enables academically defensible benchmark comparisons.
