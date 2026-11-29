"""Integration tests for end-to-end task attribution and export pipeline."""

import os
import sys
import time
import tempfile
from pathlib import Path
import pytest

from greengauge.monitoring.hardware_detector import HardwareDetector
from greengauge.processes.membership_manager import TaskMembershipManager
from greengauge.processes.process_sampler import ProcessSampler
from greengauge.attribution.attribution_engine import TaskAttributionEngine
from greengauge.reporting.report_service import ReportService
from greengauge.reporting.export_service import ExportService
from greengauge.measurement.base_adapter import RawEngineResult


def test_full_attribution_and_export_pipeline():
    current_pid = os.getpid()
    manager = TaskMembershipManager(root_pids=[current_pid], include_children=False)
    sampler = ProcessSampler(membership_manager=manager, interval_sec=0.1)

    sampler.start()
    # Do some CPU work in test thread
    _ = sum(i * i for i in range(500000))
    time.sleep(0.1)
    obs = sampler.tick()
    sampler.stop()

    assert len(sampler.observations) > 0

    mock_engine_result = RawEngineResult(
        engine_name="codecarbon",
        session_id="integration_test_sess",
        tracking_mode="machine",
        duration_seconds=0.5,
        cpu_energy_kwh=0.0001,
        ram_energy_kwh=0.00005,
        gpu_energy_kwh=0.0,
        total_energy_kwh=0.00015,
        co2_emissions_kg=0.0001,
    )

    hw = HardwareDetector.get_hardware_profile()
    summary = TaskAttributionEngine.attribute(
        session_id="integration_test_sess",
        engine_result=mock_engine_result,
        observations=sampler.observations,
        has_discrete_gpu=hw.has_dedicated_gpu,
        carbon_intensity_g_kwh=708.2,
        carbon_region="IN",
    )

    assert summary.session_id == "integration_test_sess"
    assert summary.total_attributed_energy_kwh >= 0.0

    report = ReportService.generate_report(
        session_id="integration_test_sess",
        task_name="Integration Test Task",
        category="Testing",
        description="Verifies full reporting pipeline.",
        engine_result=mock_engine_result,
        attribution_summary=summary,
        members=manager.members,
        hardware_profile=hw,
    )

    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        json_file = ExportService.export_json(report, tmppath / "report.json")
        csv_file = ExportService.export_csv(report, tmppath / "report.csv")
        md_file = ExportService.export_markdown(report, tmppath / "report.md")

        assert json_file.exists() and json_file.stat().st_size > 0
        assert csv_file.exists() and csv_file.stat().st_size > 0
        assert md_file.exists() and md_file.stat().st_size > 0
