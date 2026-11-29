"""Hardware smoke tests executed on the physical host workstation.
As per Phase 1 specification: Do not require nonzero readings from very short workloads.
"""

import time
import pytest
from greengauge.monitoring.hardware_detector import HardwareDetector
from greengauge.measurement.codecarbon_adapter import CodeCarbonAdapter
from greengauge.measurement.eco2ai_adapter import Eco2AIAdapter
from greengauge.processes.membership_manager import TaskMembershipManager
from greengauge.processes.process_sampler import ProcessSampler
from greengauge.attribution.attribution_engine import TaskAttributionEngine
import os


@pytest.mark.hardware
def test_host_hardware_detection_smoke():
    profile = HardwareDetector.get_hardware_profile()
    assert profile.cpu.model != ""
    assert profile.cpu.logical_cores >= 1
    assert profile.cpu.physical_cores >= 1
    assert profile.ram.total_gb > 0.0
    assert profile.operating_system != ""
    assert profile.energy_interfaces is not None


@pytest.mark.hardware
def test_codecarbon_adapter_smoke():
    adapter = CodeCarbonAdapter()
    session_id = f"smoke_cc_{int(time.time())}"
    adapter.start(session_id=session_id, tracking_mode="process", measure_period_sec=1)
    assert adapter.is_running is True

    # Short computation without assuming nonzero energy
    _ = sum(i * i for i in range(100000))
    time.sleep(0.5)

    res = adapter.stop()
    assert adapter.is_running is False
    assert res.engine_name == "codecarbon"
    assert res.session_id == session_id
    assert res.duration_seconds > 0.0


@pytest.mark.hardware
def test_eco2ai_adapter_smoke():
    adapter = Eco2AIAdapter()
    session_id = f"smoke_eco_{int(time.time())}"
    adapter.start(session_id=session_id, tracking_mode="process", measure_period_sec=1, alpha_2_code="IN")
    assert adapter.is_running is True

    # Short computation
    _ = sum(i * i for i in range(100000))
    time.sleep(0.5)

    res = adapter.stop()
    assert adapter.is_running is False
    assert res.engine_name == "eco2ai"
    assert res.session_id == session_id
    assert res.duration_seconds > 0.0


@pytest.mark.hardware
def test_process_sampler_and_attribution_smoke():
    current_pid = os.getpid()
    manager = TaskMembershipManager(root_pids=[current_pid], include_children=True)
    sampler = ProcessSampler(membership_manager=manager, interval_sec=0.2)

    sampler.start()
    _ = sum(i * i for i in range(200000))
    time.sleep(0.2)
    obs = sampler.tick()
    sampler.stop()

    assert len(sampler.observations) >= 1
    assert obs.active_process_count >= 1

    # Synthesize with mock engine result to verify pipeline doesn't crash on live hardware metrics
    from greengauge.measurement.base_adapter import RawEngineResult
    mock_engine = RawEngineResult(
        engine_name="codecarbon",
        session_id="smoke_attrib_sess",
        tracking_mode="machine",
        duration_seconds=0.3,
        cpu_energy_kwh=0.00001,
        ram_energy_kwh=0.000005,
        gpu_energy_kwh=0.0,
        total_energy_kwh=0.000015,
        co2_emissions_kg=0.00001,
    )

    hw = HardwareDetector.get_hardware_profile()
    summary = TaskAttributionEngine.attribute(
        session_id="smoke_attrib_sess",
        engine_result=mock_engine,
        observations=sampler.observations,
        has_discrete_gpu=hw.has_dedicated_gpu,
        carbon_intensity_g_kwh=708.2,
        carbon_region="IN",
    )

    assert summary.session_id == "smoke_attrib_sess"
    assert summary.cpu_attribution_ratio <= 1.0
