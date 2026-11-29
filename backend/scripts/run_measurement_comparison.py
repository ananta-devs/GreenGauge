"""Controlled workload comparison between CodeCarbon and eco2AI engines."""

import time
import json
import numpy as np
from typing import Dict, Any
from greengauge.measurement.codecarbon_adapter import CodeCarbonAdapter
from greengauge.measurement.eco2ai_adapter import Eco2AIAdapter
from greengauge.monitoring.hardware_detector import HardwareDetector
from greengauge.config import RESULTS_DIR


def standard_matrix_workload(duration_sec: float = 4.0) -> int:
    """Standardized CPU-bound benchmark workload: 600x600 double-precision matrix multiplication."""
    start = time.time()
    iterations = 0
    while time.time() - start < duration_sec:
        a = np.random.rand(600, 600)
        b = np.random.rand(600, 600)
        _ = np.dot(a, b)
        iterations += 1
    return iterations


def run_comparison():
    print("=" * 70)
    print("GreenGauge: Sequential Measurement Engine Benchmark Comparison")
    print("CodeCarbon (Windows EMI / RAPL) vs eco2AI (TDP / Utilization Model)")
    print("=" * 70)

    hw = HardwareDetector.get_hardware_profile()
    timestamp = int(time.time())

    # -------------------------------------------------------------
    # RUN 1: CodeCarbon
    # -------------------------------------------------------------
    print("\n>>> Executing RUN 1: CodeCarbon (Machine Mode)...")
    time.sleep(1.5)  # Stabilization baseline
    cc_adapter = CodeCarbonAdapter()
    cc_session = f"compare_cc_{timestamp}"
    cc_adapter.start(session_id=cc_session, tracking_mode="machine", measure_period_sec=1)

    cc_ops = standard_matrix_workload(duration_sec=4.0)
    time.sleep(0.5)
    cc_res = cc_adapter.stop()

    print(f"CodeCarbon Run Finished:")
    print(f" - Workload Iterations: {cc_ops}")
    print(f" - Duration: {cc_res.duration_seconds:.2f} s")
    print(f" - Host CPU Energy: {cc_res.cpu_energy_kwh:.8f} kWh")
    print(f" - Host RAM Energy: {cc_res.ram_energy_kwh:.8f} kWh")
    print(f" - Host Total Energy: {cc_res.total_energy_kwh:.8f} kWh")
    print(f" - Reported CO2: {cc_res.co2_emissions_kg:.8f} kg")

    # -------------------------------------------------------------
    # COOL-DOWN & MUTEX BOUNDARY (Ensure no overlap)
    # -------------------------------------------------------------
    print("\nCooldown interval between runs (3.0 seconds)...")
    time.sleep(3.0)

    # -------------------------------------------------------------
    # RUN 2: eco2AI
    # -------------------------------------------------------------
    print(">>> Executing RUN 2: eco2AI (Machine Mode)...")
    eco_adapter = Eco2AIAdapter()
    eco_session = f"compare_eco_{timestamp}"
    eco_adapter.start(session_id=eco_session, tracking_mode="machine", measure_period_sec=1, alpha_2_code="IN")

    eco_ops = standard_matrix_workload(duration_sec=4.0)
    time.sleep(1.0)
    eco_res = eco_adapter.stop()

    print(f"eco2AI Run Finished:")
    print(f" - Workload Iterations: {eco_ops}")
    print(f" - Duration: {eco_res.duration_seconds:.2f} s")
    print(f" - Reported Total Energy: {eco_res.total_energy_kwh:.8f} kWh")
    print(f" - Reported CO2: {eco_res.co2_emissions_kg:.8f} kg")

    # -------------------------------------------------------------
    # COMPARISON SYNTHESIS
    # -------------------------------------------------------------
    print("\n" + "=" * 70)
    print("MEASUREMENT ENGINE COMPARISON SUMMARY")
    print("=" * 70)
    print(f"{'Metric':<28} | {'CodeCarbon (Windows EMI)':<22} | {'eco2AI (TDP Model)':<22}")
    print("-" * 78)
    print(f"{'Duration (s)':<28} | {cc_res.duration_seconds:<22.2f} | {eco_res.duration_seconds:<22.2f}")
    print(f"{'Matrix Operations':<28} | {cc_ops:<22} | {eco_ops:<22}")
    print(f"{'CPU Energy (kWh)':<28} | {cc_res.cpu_energy_kwh:<22.8f} | {eco_res.cpu_energy_kwh:<22.8f}")
    print(f"{'RAM Energy (kWh)':<28} | {cc_res.ram_energy_kwh:<22.8f} | {'N/A (unmodeled)':<22}")
    print(f"{'Total Energy (kWh)':<28} | {cc_res.total_energy_kwh:<22.8f} | {eco_res.total_energy_kwh:<22.8f}")
    print(f"{'CO2 Emissions (kg)':<28} | {cc_res.co2_emissions_kg:<22.8f} | {eco_res.co2_emissions_kg:<22.8f}")
    print("-" * 78)
    print("Methodological Discrepancy Analysis:")
    print("1. CodeCarbon captures CPU energy via Windows Energy Meter Interface (RAPL hardware counters).")
    print("2. eco2AI calculates energy via CPU utilization percentage multiplied by reference TDP (15.0W).")
    print("3. CodeCarbon includes a modeled RAM power contribution (~10W nominal for 16GB).")
    print("4. Notice: These values must NEVER be summed or averaged; each reflects distinct epistemic modeling.")
    print("=" * 70)

    # Save comparison artifact
    comparison_artifact = {
        "timestamp": timestamp,
        "hardware": hw.model_dump(),
        "workload": "600x600 double-precision numpy matrix dot product (4s target)",
        "codecarbon": {
            "session_id": cc_session,
            "duration_s": cc_res.duration_seconds,
            "matrix_ops": cc_ops,
            "cpu_energy_kwh": cc_res.cpu_energy_kwh,
            "ram_energy_kwh": cc_res.ram_energy_kwh,
            "total_energy_kwh": cc_res.total_energy_kwh,
            "co2_emissions_kg": cc_res.co2_emissions_kg,
            "raw_output": cc_res.raw_output_file,
            "methodology": "Windows EMI (RAPL) sensor deltas + empirical RAM power model",
        },
        "eco2ai": {
            "session_id": eco_session,
            "duration_s": eco_res.duration_seconds,
            "matrix_ops": eco_ops,
            "cpu_energy_kwh": eco_res.cpu_energy_kwh,
            "total_energy_kwh": eco_res.total_energy_kwh,
            "co2_emissions_kg": eco_res.co2_emissions_kg,
            "raw_output": eco_res.raw_output_file,
            "methodology": "CPU utilization percentage * 15.0W TDP reference model",
        },
    }

    out_file = RESULTS_DIR / f"engine_comparison_{timestamp}.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(comparison_artifact, f, indent=2)
    print(f"\nSaved comparison artifact to: {out_file}")


if __name__ == "__main__":
    run_comparison()
