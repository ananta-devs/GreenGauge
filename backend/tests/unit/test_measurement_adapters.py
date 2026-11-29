"""Unit tests for measurement adapters and engine selector mutex."""

import pytest
from greengauge.measurement.engine_selector import EngineSelector
from greengauge.measurement.codecarbon_adapter import CodeCarbonAdapter
from greengauge.measurement.eco2ai_adapter import Eco2AIAdapter


def test_engine_selector_factory():
    cc = EngineSelector.get_adapter("codecarbon")
    assert isinstance(cc, CodeCarbonAdapter)
    assert cc.engine_name == "codecarbon"

    eco = EngineSelector.get_adapter("eco2ai")
    assert isinstance(eco, Eco2AIAdapter)
    assert eco.engine_name == "eco2ai"

    with pytest.raises(ValueError):
        EngineSelector.get_adapter("unsupported_engine")


def test_adapter_double_start_guard():
    adapter = CodeCarbonAdapter()
    assert adapter.is_running is False
    # Attempting to stop when not running should raise
    with pytest.raises(RuntimeError):
        adapter.stop()


def test_engine_selector_no_active_session_stop():
    with pytest.raises(RuntimeError):
        EngineSelector.stop_session()


def test_codecarbon_csv_parsing_and_normalization(tmp_path):
    adapter = CodeCarbonAdapter()
    adapter._is_running = True
    adapter._session_id = "test_csv_norm"
    adapter._tracking_mode = "machine"
    adapter._start_time = 100.0

    csv_file = tmp_path / "codecarbon_test_csv_norm.csv"
    csv_file.write_text(
        "timestamp,project_name,run_id,duration,emissions,emissions_rate,cpu_power,gpu_power,ram_power,"
        "cpu_energy,gpu_energy,ram_energy,energy_consumed,country_name,country_iso_code,region,cpu_model,"
        "gpu_model,ram_total_size\n"
        "2026-11-29T10:00:00,GreenGauge,run-1,5.2,0.0001,0.00002,15.0,0.0,3.0,0.00005,0.0,0.00001,0.00006,"
        "India,IND,West Bengal,Intel Core i5,None,15.68\n",
        encoding="utf-8",
    )
    adapter._output_file = csv_file

    class MockTracker:
        def stop(self):
            return 0.0001

    adapter._tracker = MockTracker()
    result = adapter.stop()

    assert result.engine_name == "codecarbon"
    assert result.session_id == "test_csv_norm"
    assert result.duration_seconds == 5.2
    assert result.cpu_energy_kwh == 0.00005
    assert result.ram_energy_kwh == 0.00001
    assert result.total_energy_kwh == 0.00006
    assert result.co2_emissions_kg == 0.0001
    assert result.provenance_details.get("country_name") == "India"


def test_codecarbon_internal_energy_property_fallback():
    adapter = CodeCarbonAdapter()
    adapter._is_running = True
    adapter._session_id = "test_fallback"
    adapter._tracking_mode = "process"
    adapter._start_time = 100.0
    adapter._output_file = None  # No CSV file

    class EnergyKwh:
        def __init__(self, val):
            self.kWh = val

    class MockTrackerWithProperties:
        def __init__(self):
            self._total_cpu_energy = EnergyKwh(0.00004)
            self._total_ram_energy = EnergyKwh(0.00001)
            self._total_gpu_energy = EnergyKwh(0.0)
            self._total_energy = EnergyKwh(0.00005)

        def stop(self):
            return 0.000025

    adapter._tracker = MockTrackerWithProperties()
    result = adapter.stop()

    assert result.cpu_energy_kwh == 0.00004
    assert result.ram_energy_kwh == 0.00001
    assert result.total_energy_kwh == 0.00005
    assert result.co2_emissions_kg == 0.000025


def test_eco2ai_csv_parsing_and_normalization(tmp_path):
    adapter = Eco2AIAdapter()
    adapter._is_running = True
    adapter._session_id = "test_eco_norm"
    adapter._tracking_mode = "machine"
    adapter._start_time = 100.0

    csv_file = tmp_path / "eco2ai_test_eco_norm.csv"
    csv_file.write_text(
        "id,project_name,experiment_description,epoch,start_time,duration(s),power_consumption(kWh),"
        "CO2_emissions(kg),CPU_name,GPU_name,OS,region/country,cost\n"
        "abc-123,GreenGauge,session_test_eco_norm,1,2026-11-29 10:00:00,4.5,0.00003,0.00002,"
        "12th Gen Intel Core i5-1235U,0 device(s),Windows,IN,0\n",
        encoding="utf-8",
    )
    adapter._output_file = csv_file

    class MockEcoTracker:
        def stop(self):
            pass

    adapter._tracker = MockEcoTracker()
    result = adapter.stop()

    assert result.engine_name == "eco2ai"
    assert result.session_id == "test_eco_norm"
    assert result.duration_seconds == 4.5
    assert result.cpu_energy_kwh == 0.00003
    assert result.total_energy_kwh == 0.00003
    assert result.co2_emissions_kg == 0.00002
    assert "Intel Core i5" in result.hardware_notes


def test_codecarbon_safe_float_with_nan_and_na(tmp_path):
    from greengauge.measurement.codecarbon_adapter import safe_float
    assert safe_float("N/A") == 0.0
    assert safe_float("NA") == 0.0
    assert safe_float(None) == 0.0
    assert safe_float("") == 0.0
    assert safe_float("  0.0005  ") == 0.0005
    assert safe_float(0.0005) == 0.0005

    adapter = CodeCarbonAdapter()
    adapter._is_running = True
    adapter._session_id = "test_na_csv"
    adapter._tracking_mode = "machine"
    adapter._start_time = 100.0

    csv_file = tmp_path / "codecarbon_na.csv"
    csv_file.write_text(
        "timestamp,project_name,run_id,duration,emissions,emissions_rate,cpu_power,gpu_power,ram_power,"
        "cpu_energy,gpu_energy,ram_energy,energy_consumed,country_name,country_iso_code,region,cpu_model,"
        "gpu_model,ram_total_size\n"
        "2026-11-29T10:00:00,GreenGauge,run-1,N/A,N/A,N/A,15.0,0.0,3.0,0.00008,N/A,0.00002,0.00010,"
        "India,IND,West Bengal,Intel Core i5,None,N/A\n",
        encoding="utf-8",
    )
    adapter._output_file = csv_file

    class MockTracker:
        def stop(self):
            return None

    adapter._tracker = MockTracker()
    result = adapter.stop()
    assert result.cpu_energy_kwh == 0.00008
    assert result.ram_energy_kwh == 0.00002
    assert result.total_energy_kwh == 0.00010


def test_eco2ai_safe_float_with_nan_and_na(tmp_path):
    from greengauge.measurement.eco2ai_adapter import safe_float
    assert safe_float("N/A") == 0.0
    assert safe_float("None") == 0.0
    assert safe_float("  0.00025  ") == 0.00025

    adapter = Eco2AIAdapter()
    adapter._is_running = True
    adapter._session_id = "test_eco_na"
    adapter._tracking_mode = "machine"
    adapter._start_time = 100.0

    csv_file = tmp_path / "eco2ai_na.csv"
    csv_file.write_text(
        "id,project_name,experiment_description,epoch,start_time,duration(s),power_consumption(kWh),"
        "CO2_emissions(kg),CPU_name,GPU_name,OS,region/country,cost\n"
        "abc-123,GreenGauge,session_test_eco_na,1,2026-11-29 10:00:00,5.0,0.00005,N/A,"
        "12th Gen Intel Core i5-1235U,N/A,Windows,IN,N/A\n",
        encoding="utf-8",
    )
    adapter._output_file = csv_file

    class MockEcoTracker:
        def stop(self):
            pass

    adapter._tracker = MockEcoTracker()
    result = adapter.stop()
    assert result.cpu_energy_kwh == 0.00005
    assert result.co2_emissions_kg == 0.0
    assert result.duration_seconds == 5.0

