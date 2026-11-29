"""Test script validating CodeCarbon measurement adapter on host hardware."""

import time
import numpy as np
from greengauge.measurement.codecarbon_adapter import CodeCarbonAdapter


def run_cpu_workload(duration_sec: float = 3.0):
    """Executes a busy CPU-bound matrix multiplication loop."""
    start = time.time()
    count = 0
    while time.time() - start < duration_sec:
        a = np.random.rand(500, 500)
        b = np.random.rand(500, 500)
        _ = np.dot(a, b)
        count += 1
    return count


def test_codecarbon():
    print("=" * 60)
    print("GreenGauge: Testing CodeCarbon Adapter")
    print("=" * 60)

    # 1. Machine Mode Test
    adapter = CodeCarbonAdapter()
    session_id = f"test_cc_machine_{int(time.time())}"
    print(f"\n[1] Starting CodeCarbon in MACHINE mode (session: {session_id})...")
    adapter.start(session_id=session_id, tracking_mode="machine", measure_period_sec=1)

    print("Running controlled CPU matrix workload (3.5 seconds)...")
    ops = run_cpu_workload(3.5)
    print(f"Completed {ops} matrix multiplications.")

    res = adapter.stop()
    print(f"Machine Mode Results:")
    print(f" - Duration: {res.duration_seconds:.2f} s")
    print(f" - CPU Energy: {res.cpu_energy_kwh:.8f} kWh")
    print(f" - RAM Energy: {res.ram_energy_kwh:.8f} kWh")
    print(f" - Total Energy: {res.total_energy_kwh:.8f} kWh")
    print(f" - CO2 Emissions: {res.co2_emissions_kg:.8f} kg")
    print(f" - Raw File: {res.raw_output_file}")

    # 2. Process Mode Test
    session_id_proc = f"test_cc_proc_{int(time.time())}"
    print(f"\n[2] Starting CodeCarbon in PROCESS mode (session: {session_id_proc})...")
    adapter.start(session_id=session_id_proc, tracking_mode="process", measure_period_sec=1)

    print("Running controlled CPU matrix workload (3.5 seconds)...")
    ops = run_cpu_workload(3.5)
    print(f"Completed {ops} matrix multiplications.")

    res_proc = adapter.stop()
    print(f"Process Mode Results:")
    print(f" - Duration: {res_proc.duration_seconds:.2f} s")
    print(f" - CPU Energy: {res_proc.cpu_energy_kwh:.8f} kWh")
    print(f" - RAM Energy: {res_proc.ram_energy_kwh:.8f} kWh")
    print(f" - Total Energy: {res_proc.total_energy_kwh:.8f} kWh")
    print(f" - CO2 Emissions: {res_proc.co2_emissions_kg:.8f} kg")
    print(f" - Raw File: {res_proc.raw_output_file}")

    print("=" * 60)
    print("CodeCarbon Adapter validation completed successfully.")


if __name__ == "__main__":
    test_codecarbon()
