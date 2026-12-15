"""Regional grid carbon intensity service with explicit provenance."""

from typing import Dict, Optional
from pydantic import BaseModel


class CarbonIntensityRecord(BaseModel):
    region_code: str
    region_name: str
    intensity_g_kwh: float  # gCO2e per kWh
    intensity_kg_mwh: float  # kgCO2e per MWh (numerically equal to g/kWh)
    data_year: int
    source_name: str
    source_citation: str
    is_fallback: bool = False


# Verified regional datasets (Offline-first, academic citations)
CARBON_INTENSITY_DATABASE: Dict[str, CarbonIntensityRecord] = {
    "IN": CarbonIntensityRecord(
        region_code="IN",
        region_name="India (National Grid Average)",
        intensity_g_kwh=708.2,
        intensity_kg_mwh=708.2,
        data_year=2023,
        source_name="Central Electricity Authority (CEA)",
        source_citation="CO2 Baseline Database for the Indian Power Sector, User Guide Version 19.0, December 2023.",
    ),
    "US": CarbonIntensityRecord(
        region_code="US",
        region_name="United States (eGRID Average)",
        intensity_g_kwh=388.0,
        intensity_kg_mwh=388.0,
        data_year=2022,
        source_name="US Environmental Protection Agency (EPA)",
        source_citation="EPA Emissions & Generation Resource Integrated Database (eGRID2022).",
    ),
    "EU": CarbonIntensityRecord(
        region_code="EU",
        region_name="European Union (EU-27 Average)",
        intensity_g_kwh=230.0,
        intensity_kg_mwh=230.0,
        data_year=2023,
        source_name="European Environment Agency (EEA)",
        source_citation="EEA Greenhouse Gas Emission Intensity of Electricity Generation, 2023.",
    ),
    "GB": CarbonIntensityRecord(
        region_code="GB",
        region_name="United Kingdom",
        intensity_g_kwh=207.0,
        intensity_kg_mwh=207.0,
        data_year=2023,
        source_name="UK DEFRA",
        source_citation="UK Government GHG Conversion Factors for Company Reporting, 2023.",
    ),
    "GLOBAL": CarbonIntensityRecord(
        region_code="GLOBAL",
        region_name="Global World Average Fallback",
        intensity_g_kwh=475.0,
        intensity_kg_mwh=475.0,
        data_year=2022,
        source_name="International Energy Agency (IEA)",
        source_citation="IEA World Energy Outlook / Global Energy & Climate Model 2022.",
        is_fallback=True,
    ),
}


class CarbonIntensityService:
    """Provides regional emission factors with verifiable provenance."""

    @classmethod
    def get_intensity(cls, region_code: str = "IN") -> CarbonIntensityRecord:
        normalized = region_code.upper().strip()
        if normalized in CARBON_INTENSITY_DATABASE:
            return CARBON_INTENSITY_DATABASE[normalized]
        # Return global fallback if code is not found
        fallback = CARBON_INTENSITY_DATABASE["GLOBAL"]
        return CarbonIntensityRecord(
            region_code=normalized,
            region_name=f"Custom/Unknown Region ({normalized}) - using Global fallback",
            intensity_g_kwh=fallback.intensity_g_kwh,
            intensity_kg_mwh=fallback.intensity_kg_mwh,
            data_year=fallback.data_year,
            source_name=fallback.source_name,
            source_citation=fallback.source_citation,
            is_fallback=True,
        )

    @classmethod
    def create_custom_intensity(
        cls,
        region_code: str,
        region_name: str,
        intensity_g_kwh: float,
        data_year: int,
        source_name: str,
    ) -> CarbonIntensityRecord:
        """Allows user to define custom or experimental grid emission factors."""
        return CarbonIntensityRecord(
            region_code=region_code.upper().strip(),
            region_name=region_name,
            intensity_g_kwh=intensity_g_kwh,
            intensity_kg_mwh=intensity_g_kwh,
            data_year=data_year,
            source_name=source_name,
            source_citation="User-configured emission factor.",
            is_fallback=False,
        )

"""Emissions calculator converting energy to equivalent carbon emissions."""

from typing import Dict, Any
from pydantic import BaseModel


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
