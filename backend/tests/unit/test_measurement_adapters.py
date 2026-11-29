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
