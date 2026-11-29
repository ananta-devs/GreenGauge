"""Unit tests for monitoring package."""

import pytest
from greengauge.monitoring.hardware_detector import HardwareDetector, HardwareProfile
from greengauge.monitoring.cpu_monitor import CPUMonitor, HostCPUSnapshot
from greengauge.monitoring.memory_monitor import MemoryMonitor, HostMemorySnapshot
from greengauge.monitoring.gpu_monitor import GPUMonitor, GPUSnapshot


def test_hardware_detector_profile():
    profile = HardwareDetector.get_hardware_profile()
    assert isinstance(profile, HardwareProfile)
    assert profile.operating_system != ""
    assert profile.cpu.logical_cores >= 1
    assert profile.cpu.physical_cores >= 1
    assert profile.cpu.manufacturer != ""
    assert profile.ram.total_gb > 0.0
    assert profile.energy_interfaces is not None
    # Verify library version detection
    assert profile.codecarbon_version is not None
    assert profile.eco2ai_version is not None
    # Verify GPU list is present (integrated or dedicated)
    assert isinstance(profile.gpus, list)


def test_cpu_monitor_sample_and_delta():
    monitor = CPUMonitor()
    snap1 = monitor.sample()
    assert isinstance(snap1, HostCPUSnapshot)
    assert snap1.total_active_sec >= 0.0
    assert snap1.idle_sec >= 0.0

    snap2 = HostCPUSnapshot(
        timestamp=snap1.timestamp + 1.0,
        user_sec=snap1.user_sec + 2.5,
        system_sec=snap1.system_sec + 0.5,
        idle_sec=snap1.idle_sec + 7.0,
        total_active_sec=snap1.total_active_sec + 3.0,
        cpu_percent=30.0,
    )
    delta_active = CPUMonitor.calculate_delta_active(snap1, snap2)
    assert pytest.approx(delta_active, 0.01) == 3.0


def test_memory_monitor_sample():
    monitor = MemoryMonitor()
    snap = monitor.sample()
    assert isinstance(snap, HostMemorySnapshot)
    assert snap.total_bytes > 0
    assert snap.available_bytes > 0
    assert snap.percent >= 0.0


def test_gpu_monitor_fallback():
    monitor = GPUMonitor()
    snap = monitor.sample()
    assert isinstance(snap, GPUSnapshot)
    # If no NVIDIA GPU, must cleanly report is_supported=False without crashing
    if not snap.is_supported:
        assert "unallocated" in snap.notes or "unavailable" in snap.notes
    monitor.close()
