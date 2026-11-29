# Metric Definitions & Provenance Standard

| Metric Name | Symbol | Unit | Epistemic Class | Source / Calculation |
|---|---|---|---|---|
| Host Active CPU Time | $\Delta \tau_{host}$ | Seconds | Direct Measurement | Sum of active (non-idle) user + system CPU seconds across all CPU cores via `psutil.cpu_times()`. |
| Task Active CPU Time | $\Delta \tau_{task}$ | Seconds | Direct Measurement | Sum of user + system CPU seconds consumed by all processes in the task membership set via `psutil.Process.cpu_times()`. |
| Task CPU Attribution Share | $\alpha_{cpu}$ | Dimensionless $[0.0, 1.0]$ | Mathematical Derived | $\alpha_{cpu} = \frac{\Delta \tau_{task}}{\Delta \tau_{host}}$. Represents proportion of host processing power dedicated to task. |
| Host CPU Energy | $E_{cpu}^{host}$ | kWh | Sensor Reading / Library Model | Measured via Windows EMI (RAPL) in CodeCarbon or estimated via TDP curve in eco2AI. |
| Task Attributed CPU Energy | $E_{cpu}^{task}$ | kWh | Attributed Estimate | $E_{cpu}^{task} = \alpha_{cpu} \times E_{cpu}^{host}$. |
| Host RAM Energy | $E_{ram}^{host}$ | kWh | Library Modeled | Empirical estimate based on system memory capacity (~10W model). |
| Task Attributed RAM Energy | $E_{ram}^{task}$ | kWh | Attributed Estimate | Apportioned by task memory footprint ratio $\frac{\overline{M}_{task}}{M_{total}}$. |
| GPU Device Energy | $E_{gpu}^{host}$ | kWh | Sensor Reading / Context | Direct power integration via NVML if discrete GPU exists; 0.0 / unallocated on integrated graphics. |
| Total Attributed Task Energy | $E_{total}^{task}$ | kWh | Attributed Estimate | Sum of valid task-attributed components ($E_{cpu}^{task} + E_{ram}^{task}$). |
| Carbon Intensity | $I_{grid}$ | gCO₂e/kWh | Configuration / Metadata | Regional electricity grid carbon intensity factor. |
| Task CO₂e Emissions | $C_{task}$ | gCO₂e | Derived Metric | $C_{task} = E_{total}^{task} \times I_{grid}$. |
| Completeness Flag | $K$ | Categorical | Metadata | One of `COMPLETE`, `PARTIAL_CPU_ONLY`, `ESTIMATED_MODEL`. |
