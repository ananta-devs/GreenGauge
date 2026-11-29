"""End-to-End Task Attribution validation script."""

import os
import sys
import time
import subprocess
from pathlib import Path

from greengauge.monitoring.hardware_detector import HardwareDetector
from greengauge.processes.membership_manager import TaskMembershipManager
from greengauge.processes.process_sampler import ProcessSampler
from greengauge.measurement.codecarbon_adapter import CodeCarbonAdapter
from greengauge.attribution.attribution_engine import TaskAttributionEngine
from greengauge.reporting.report_service import ReportService
from greengauge.reporting.export_service import ExportService


ML_WORKLOAD_SCRIPT = """
import time
import numpy as np
from sklearn.ensemble import RandomForestClassifier

def train_workload():
    # 1. Synthesize dataset
    X = np.random.randn(2500, 30)
    y = np.random.randint(0, 2, size=2500)
    # 2. Train Random Forest
    rf = RandomForestClassifier(n_estimators=100, max_depth=12, random_state=42, n_jobs=2)
    rf.fit(X, y)

if __name__ == '__main__':
    train_workload()
"""

DATA_WORKLOAD_SCRIPT = """
import time
import numpy as np

def matrix_workload():
    start = time.time()
    while time.time() - start < 3.0:
        a = np.random.rand(400, 400)
        b = np.random.rand(400, 400)
        _ = np.dot(a, b)

if __name__ == '__main__':
    matrix_workload()
"""


def test_task_attribution():
    print("=" * 60)
    print("GreenGauge: End-to-End Task-Specific Attribution Experiment")
    print("=" * 60)

    # 1. Spawn two independent workload processes for our logical task
    python_exe = sys.executable
    print("\n[Step 1] Spawning Workload Process 1 (Scikit-Learn ML Training)...")
    proc1 = subprocess.Popen([python_exe, "-c", ML_WORKLOAD_SCRIPT])

    print("[Step 2] Spawning Workload Process 2 (NumPy Matrix Data Processing)...")
    proc2 = subprocess.Popen([python_exe, "-c", DATA_WORKLOAD_SCRIPT])

    root_pids = [proc1.pid, proc2.pid]
    session_id = f"attrib_session_{int(time.time())}"
    print(f"Task Scope Root PIDs: {root_pids} | Session ID: {session_id}")

    # 2. Initialize Task Membership & Process Sampler
    manager = TaskMembershipManager(root_pids=root_pids, include_children=True)
    sampler = ProcessSampler(membership_manager=manager, interval_sec=0.5)

    # 3. Initialize Measurement Adapter (CodeCarbon)
    adapter = CodeCarbonAdapter()
    print("\n[Step 3] Starting CodeCarbon in MACHINE mode...")
    adapter.start(session_id=session_id, tracking_mode="machine", measure_period_sec=1)

    print("[Step 4] Starting Process Resource Sampler...")
    sampler.start_background()

    # 4. Monitor until processes complete
    print("\n[Step 5] Workload executing; sampling active task processes...")
    proc1.wait()
    proc2.wait()
    time.sleep(1.0)  # Settle time for OS counters

    # 5. Stop tracking
    print("\n[Step 6] Stopping Process Sampler and Measurement Adapter...")
    sampler.stop()
    engine_result = adapter.stop()

    print(f"Engine Measurement Complete:")
    print(f" - Duration: {engine_result.duration_seconds:.2f} s")
    print(f" - Host CPU Energy: {engine_result.cpu_energy_kwh:.8f} kWh")
    print(f" - Host RAM Energy: {engine_result.ram_energy_kwh:.8f} kWh")
    print(f" - Host Total Energy: {engine_result.total_energy_kwh:.8f} kWh")

    # 6. Run Task Attribution Engine
    print("\n[Step 7] Executing Task Attribution Engine...")
    hw_profile = HardwareDetector.get_hardware_profile()
    attribution_summary = TaskAttributionEngine.attribute(
        session_id=session_id,
        engine_result=engine_result,
        observations=sampler.observations,
        has_discrete_gpu=hw_profile.has_dedicated_gpu,
        carbon_intensity_g_kwh=708.2,  # India CEA baseline
        carbon_region="IN",
    )

    print("\nAttribution Results:")
    print(f" - Completeness: {attribution_summary.completeness.value}")
    print(f" - Task Active CPU Time: {attribution_summary.task_cpu_time_sec:.4f} s")
    print(f" - Host Active CPU Time: {attribution_summary.host_cpu_time_sec:.4f} s")
    print(f" - CPU Attribution Ratio (alpha): {attribution_summary.cpu_attribution_ratio:.4f} ({attribution_summary.cpu_attribution_ratio:.1%})")
    print(f" - Attributed Task Energy: {attribution_summary.total_attributed_energy_kwh:.8f} kWh ({attribution_summary.total_attributed_energy_joules:.2f} Joules)")
    print(f" - Attributed CO2e Emissions: {attribution_summary.total_attributed_co2e_g:.6f} gCO2e")

    # 7. Generate Full Session Report and Export
    print("\n[Step 8] Generating Session Telemetry Reports...")
    report = ReportService.generate_report(
        session_id=session_id,
        task_name="Train ML Model & NumPy Matrix Processing",
        category="Machine Learning",
        description="End-to-end task attribution test across two independent process roots.",
        engine_result=engine_result,
        attribution_summary=attribution_summary,
        members=manager.members,
        hardware_profile=hw_profile,
    )

    json_path = ExportService.export_json(report)
    csv_path = ExportService.export_csv(report)
    md_path = ExportService.export_markdown(report)

    print(f"Reports successfully exported:")
    print(f" - JSON: {json_path}")
    print(f" - CSV:  {csv_path}")
    print(f" - MD:   {md_path}")

    # Validate assertions
    assert attribution_summary.total_attributed_energy_kwh > 0.0, "Expected non-zero attributed task energy"
    assert attribution_summary.cpu_attribution_ratio <= 1.0, "Attribution ratio must not exceed 1.0"
    assert json_path.exists() and csv_path.exists() and md_path.exists()

    print("=" * 60)
    print("End-to-End Task Attribution validation completed successfully.")


if __name__ == "__main__":
    test_task_attribution()
