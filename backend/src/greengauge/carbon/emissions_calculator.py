"""Emissions calculator converting energy to equivalent carbon emissions."""

from typing import Dict, Any
from pydantic import BaseModel
from .carbon_intensity import CarbonIntensityRecord, CarbonIntensityService


class EmissionResult(BaseModel):
    energy_kwh: float
    energy_joules: float
    intensity_g_kwh: float
    emissions_g_co2e: float
    emissions_kg_co2e: float
    region_code: str
    region_name: str
    source_citation: str


class EmissionsCalculator:
    """Calculates greenhouse gas emissions (CO2e) from energy metrics."""

    @classmethod
    def calculate(
        cls, energy_kwh: float, region_code: str = "IN"
    ) -> EmissionResult:
        intensity_record = CarbonIntensityService.get_intensity(region_code)
        intensity_val = intensity_record.intensity_g_kwh

        g_co2e = energy_kwh * intensity_val
        kg_co2e = g_co2e / 1000.0
        joules = energy_kwh * 3_600_000.0

        return EmissionResult(
            energy_kwh=round(energy_kwh, 9),
            energy_joules=round(joules, 4),
            intensity_g_kwh=intensity_val,
            emissions_g_co2e=round(g_co2e, 6),
            emissions_kg_co2e=round(kg_co2e, 9),
            region_code=intensity_record.region_code,
            region_name=intensity_record.region_name,
            source_citation=intensity_record.source_citation,
        )
