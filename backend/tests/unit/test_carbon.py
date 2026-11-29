"""Unit tests for carbon intensity service and emissions calculator."""

import pytest
from greengauge.carbon.carbon_intensity import (
    CarbonIntensityService,
    CarbonIntensityRecord,
    CARBON_INTENSITY_DATABASE,
)
from greengauge.carbon.emissions_calculator import EmissionsCalculator, EmissionResult


def test_carbon_intensity_known_regions():
    rec_in = CarbonIntensityService.get_intensity("IN")
    assert rec_in.region_code == "IN"
    assert rec_in.intensity_g_kwh == 708.2
    assert rec_in.is_fallback is False

    rec_us = CarbonIntensityService.get_intensity("US")
    assert rec_us.region_code == "US"
    assert rec_us.intensity_g_kwh == 388.0
    assert rec_us.is_fallback is False


def test_carbon_intensity_fallback():
    rec_unknown = CarbonIntensityService.get_intensity("XYZ_COUNTRY")
    assert rec_unknown.is_fallback is True
    assert rec_unknown.intensity_g_kwh == 475.0  # Global fallback value


def test_custom_intensity():
    custom = CarbonIntensityService.create_custom_intensity(
        region_code="TEST",
        region_name="Test Grid",
        intensity_g_kwh=550.0,
        data_year=2024,
        source_name="Custom Lab Test",
    )
    assert custom.region_code == "TEST"
    assert custom.intensity_g_kwh == 550.0
    assert custom.intensity_kg_mwh == 550.0


def test_emissions_calculator():
    # 2.0 kWh in India (708.2 g/kWh) -> 1416.4 gCO2e -> 1.4164 kgCO2e -> 7,200,000 Joules
    res = EmissionsCalculator.calculate(energy_kwh=2.0, region_code="IN")
    assert isinstance(res, EmissionResult)
    assert res.energy_kwh == 2.0
    assert res.energy_joules == 7_200_000.0
    assert pytest.approx(res.emissions_g_co2e, 0.01) == 1416.4
    assert pytest.approx(res.emissions_kg_co2e, 0.0001) == 1.4164
