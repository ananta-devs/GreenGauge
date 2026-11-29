"""Unit tests for Task Attribution Engine and allocators."""

import pytest
from greengauge.attribution.cpu_allocator import CPUAllocator
from greengauge.attribution.ram_allocator import RAMAllocator
from greengauge.attribution.gpu_allocator import GPUAllocator
from greengauge.attribution.provenance import (
    EpistemicClass,
    CompletenessStatus,
    AttributionSummary,
)
from greengauge.attribution.attribution_engine import TaskAttributionEngine
from greengauge.measurement.base_adapter import RawEngineResult
from greengauge.processes.process_sampler import TaskIntervalObservation


def test_cpu_allocator_normal():
    # 5 seconds task CPU out of 20 seconds host CPU with 0.1 kWh host energy
    comp = CPUAllocator.allocate(
        task_cpu_sec=5.0,
        host_cpu_sec=20.0,
        host_cpu_energy_kwh=0.1,
        engine_name="codecarbon",
    )
    assert comp.allocation_ratio == 0.25
    assert comp.attributed_energy_kwh == 0.025
    assert comp.epistemic_class == EpistemicClass.ATTRIBUTED_TASK_ESTIMATE
    assert comp.is_included_in_task_total is True


def test_cpu_allocator_zero_cases():
    # Zero host CPU time
    comp1 = CPUAllocator.allocate(
        task_cpu_sec=5.0, host_cpu_sec=0.0, host_cpu_energy_kwh=0.1, engine_name="codecarbon"
    )
    assert comp1.allocation_ratio == 0.0
    assert comp1.attributed_energy_kwh == 0.0

    # Zero task CPU time
    comp2 = CPUAllocator.allocate(
        task_cpu_sec=0.0, host_cpu_sec=20.0, host_cpu_energy_kwh=0.1, engine_name="codecarbon"
    )
    assert comp2.allocation_ratio == 0.0
    assert comp2.attributed_energy_kwh == 0.0


def test_cpu_allocator_clamp_anomaly():
    # Task CPU unexpectedly larger than host CPU due to race condition
    comp = CPUAllocator.allocate(
        task_cpu_sec=25.0, host_cpu_sec=20.0, host_cpu_energy_kwh=0.1, engine_name="codecarbon"
    )
    assert comp.allocation_ratio == 1.0
    assert comp.attributed_energy_kwh == 0.1


def test_ram_allocator():
    # 2 GB task RSS out of 16 GB host total RAM
    task_rss = 2 * (1024 ** 3)
    host_ram = 16 * (1024 ** 3)
    comp = RAMAllocator.allocate(
        task_mean_rss_bytes=task_rss,
        host_total_ram_bytes=host_ram,
        host_ram_energy_kwh=0.04,
        engine_name="codecarbon",
    )
    assert comp.allocation_ratio == 0.125
    assert comp.attributed_energy_kwh == 0.005
    assert comp.is_included_in_task_total is True


def test_gpu_allocator_integrated():
    comp = GPUAllocator.allocate(has_discrete_gpu=False, host_gpu_energy_kwh=0.0)
    assert comp.epistemic_class == EpistemicClass.UNSUPPORTED
    assert comp.is_included_in_task_total is False
    assert comp.attributed_energy_kwh == 0.0


def test_gpu_allocator_discrete_context_only():
    # Discrete GPU present, but no per-process metrics
    comp = GPUAllocator.allocate(has_discrete_gpu=True, host_gpu_energy_kwh=0.08, task_gpu_utilization=0.0)
    assert comp.epistemic_class == EpistemicClass.CONTEXT_ONLY
    assert comp.is_included_in_task_total is False
    assert comp.attributed_energy_kwh == 0.0
    assert comp.raw_source_energy_kwh == 0.08


def test_attribution_engine_synthesis():
    engine_res = RawEngineResult(
        engine_name="codecarbon",
        session_id="test_sess",
        tracking_mode="machine",
        duration_seconds=10.0,
        cpu_energy_kwh=0.01,
        ram_energy_kwh=0.005,
        gpu_energy_kwh=0.0,
        total_energy_kwh=0.015,
        co2_emissions_kg=0.01,
    )

    observations = [
        TaskIntervalObservation(
            timestamp=100.0,
            elapsed_seconds=1.0,
            task_cpu_user_sec=0.4,
            task_cpu_sys_sec=0.1,
            task_cpu_total_sec=0.5,
            task_delta_cpu_sec=0.5,
            host_delta_cpu_sec=2.0,
            task_cpu_share=0.25,
            task_rss_bytes=1024 * 1024 * 500,
            task_rss_mb=500.0,
            host_rss_bytes=1024 * 1024 * 8000,
            active_process_count=1,
            total_member_count=1,
        ),
        TaskIntervalObservation(
            timestamp=101.0,
            elapsed_seconds=2.0,
            task_cpu_user_sec=0.8,
            task_cpu_sys_sec=0.2,
            task_cpu_total_sec=1.0,
            task_delta_cpu_sec=0.5,
            host_delta_cpu_sec=2.0,
            task_cpu_share=0.25,
            task_rss_bytes=1024 * 1024 * 500,
            task_rss_mb=500.0,
            host_rss_bytes=1024 * 1024 * 8000,
            active_process_count=1,
            total_member_count=1,
        ),
    ]

    summary = TaskAttributionEngine.attribute(
        session_id="test_sess",
        engine_result=engine_res,
        observations=observations,
        has_discrete_gpu=False,
        carbon_intensity_g_kwh=708.2,
        carbon_region="IN",
    )

    assert summary.session_id == "test_sess"
    assert summary.cpu_attribution_ratio == 0.25  # 1.0s / 4.0s
    assert summary.total_attributed_energy_kwh > 0.0
    assert summary.total_attributed_co2e_g > 0.0
    assert summary.completeness in (CompletenessStatus.COMPLETE, CompletenessStatus.PARTIAL_CPU_ONLY)


def test_cpu_allocator_unsupported_energy():
    comp = CPUAllocator.allocate(
        task_cpu_sec=5.0, host_cpu_sec=20.0, host_cpu_energy_kwh=0.0, engine_name="codecarbon"
    )
    assert comp.allocation_ratio == 0.25
    assert comp.attributed_energy_kwh == 0.0
    assert comp.epistemic_class == EpistemicClass.UNSUPPORTED
    assert comp.is_included_in_task_total is False


def test_attribution_engine_unavailable():
    engine_res = RawEngineResult(
        engine_name="codecarbon",
        session_id="test_sess_zero",
        tracking_mode="machine",
        duration_seconds=5.0,
        cpu_energy_kwh=0.0,
        ram_energy_kwh=0.0,
        gpu_energy_kwh=0.0,
        total_energy_kwh=0.0,
        co2_emissions_kg=0.0,
    )
    summary = TaskAttributionEngine.attribute(
        session_id="test_sess_zero",
        engine_result=engine_res,
        observations=[],
        has_discrete_gpu=False,
    )
    assert summary.completeness == CompletenessStatus.UNAVAILABLE
    assert summary.total_attributed_energy_kwh == 0.0


def test_attribution_engine_host_cpu_fallback_decoupled():
    # Test case where task CPU > 0, but host active delta was 0 (sparse OS interval)
    engine_res = RawEngineResult(
        engine_name="codecarbon",
        session_id="test_sess_fallback",
        tracking_mode="machine",
        duration_seconds=2.0,
        cpu_energy_kwh=0.0001,
        ram_energy_kwh=0.00005,
        gpu_energy_kwh=0.0,
        total_energy_kwh=0.00015,
        co2_emissions_kg=0.0001,
    )
    obs = [
        TaskIntervalObservation(
            timestamp=100.0,
            elapsed_seconds=1.0,
            task_cpu_user_sec=0.5,
            task_cpu_sys_sec=0.1,
            task_cpu_total_sec=0.6,
            task_delta_cpu_sec=0.6,
            host_delta_cpu_sec=0.0,  # Host delta active reported 0
            task_cpu_share=0.0,
            task_rss_bytes=1024 * 1024 * 100,
            task_rss_mb=100.0,
            host_rss_bytes=1024 * 1024 * 8000,
            active_process_count=1,
            total_member_count=1,
        )
    ]
    summary = TaskAttributionEngine.attribute(
        session_id="test_sess_fallback",
        engine_result=engine_res,
        observations=obs,
        has_discrete_gpu=False,
    )
    # The decoupled fallback should have estimated host CPU from duration * cores (> 0)
    assert summary.host_cpu_time_sec > 0.0
    assert summary.cpu_attribution_ratio > 0.0
    assert summary.total_attributed_energy_kwh > 0.0

