# ADR-005: Regional Carbon Intensity and Provenance Tracking

## Status
Accepted

## Context
Calculating equivalent greenhouse gas emissions (CO₂e) requires a grid emission factor. Commercial IP geolocation and paid carbon APIs introduce external dependencies, privacy leakage, and network failure modes.

## Decision
1. Implement a local `CarbonIntensityService` populated with validated national and regional emission factors (e.g. India CEA ~708.2 gCO₂e/kWh, US EPA ~388 gCO₂e/kWh, global fallback 475 gCO₂e/kWh).
2. Allow user manual override of emission coefficients.
3. Explicitly persist the intensity value, unit (gCO₂e/kWh), region name, reference year, and source organization in every session record.

## Consequences
- 100% offline functionality.
- High transparency and verifiable citations for academic reporting.
