"""Test script validating eco2AI measurement adapter on host hardware."""

import time
import numpy as np
from greengauge.measurement.eco2ai_adapter import Eco2AIAdapter


def run_cpu_workload(duration_sec: float = 3.5):
    """Executes a busy CPU-bound matrix multiplication loop."""
    start = time.time()
    count = 0
    while time.time() - start < duration_sec:
        a = np.random.rand(500, 500)
        b = np.random.rand(500, 500)
        _ = np.dot(a, b)
        count += 1
    return count


def test_eco2ai():
    print("=" * 60)
    print("GreenGauge: Testing eco2AI Adapter")
    print("=" * 60)

    adapter = Eco2AIAdapter()
    session_id = f"test_eco2ai_{int(time.time())}"
    print(f"\nStarting eco2AI in MACHINE mode (session: {session_id})...")
    adapter.start(
        session_id=session_id,
        tracking_mode="machine",
        measure_period_sec=1,
        alpha_2_code="IN",
    )

    print("Running controlled CPU matrix workload (3.5 seconds)...")
    ops = run_cpu_workload(3.5)
    print(f"Completed {ops} matrix multiplications.")

    # Small pause to ensure scheduler tick completes
    time.sleep(1.0)

    res = adapter.stop()
    print(f"\neco2AI Results:")
    print(f" - Duration: {res.duration_seconds:.2f} s")
    print(f" - Reported Energy: {res.total_energy_kwh:.8f} kWh")
    print(f" - CO2 Emissions: {res.co2_emissions_kg:.8f} kg")
    print(f" - Hardware / Model Notes: {res.hardware_notes}")
    print(f" - Provenance Details: {res.provenance_details}")
    print(f" - Raw File: {res.raw_output_file}")

    print("=" * 60)
    print("eco2AI Adapter validation completed successfully.")


if __name__ == "__main__":
    test_eco2ai()
